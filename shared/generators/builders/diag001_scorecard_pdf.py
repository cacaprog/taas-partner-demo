"""Entregável 2 PDF — Data Quality Scorecard builder."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from .diag001_models import (
    EngagementConfig,
    PiiCheckReport,
    QualityDimension,
    ScorecardResult,
    ScorecardSourceResult,
)
from .diag001_pdf_utils import compile_pdf
from .diag001_vertical_config import VerticalConfig

_TEMPLATES_DIR = Path(__file__).parents[2] / "templates" / "diag001"

_DIM_ORDER = ["completude", "consistencia", "temporalidade", "granularidade", "lgpd_conformidade"]

_STATUS_THRESHOLDS = {"ok": 85, "warning": 65}


def _status(score: float) -> str:
    if score >= _STATUS_THRESHOLDS["ok"]:
        return "ok"
    if score >= _STATUS_THRESHOLDS["warning"]:
        return "warning"
    return "blocked"


def _derive_dimensions(
    source_name: str,
    quality_report: dict,
    gate1: dict,
    pii_report: PiiCheckReport,
    weights: dict[str, float],
) -> dict[str, QualityDimension]:
    """Derive 5 quality dimensions for a single source from gate1 + quality metrics."""
    checks = {c["name"]: c for c in gate1.get("checks", [])}
    qm = quality_report

    customer_id_fill = float(qm.get("customer_id_fill_rate", 0.80))
    channel_fill = float(qm.get("channel_source_fill_rate", 0.80))
    history_months = float(qm.get("history_months", 18.0))
    neg_gmv_check = checks.get("negative_gmv", {})
    dup_ok = checks.get("duplicate_order_ids", {}).get("passed", True)
    schema_ok = checks.get("schema_compliance", {}).get("passed", True)
    mrr_mismatch = bool(qm.get("mrr_mismatch", False))

    if "orders" in source_name or "subscriptions" in source_name or "accounts" in source_name:
        completude_score = round(customer_id_fill * 100)
        completude_just = f"customer_id fill rate: {customer_id_fill * 100:.1f}%"
    else:
        completude_score = round(channel_fill * 100)
        completude_just = f"channel_source fill rate: {channel_fill * 100:.1f}%"

    consistency_deductions = 0
    consistency_notes = []
    if not neg_gmv_check.get("passed", True):
        consistency_deductions += 12
        consistency_notes.append("pedidos com GMV negativo detectados")
    if not dup_ok:
        consistency_deductions += 5
        consistency_notes.append("IDs duplicados encontrados")
    if mrr_mismatch:
        consistency_deductions += 15
        consistency_notes.append("MRR do CRM difere do sistema financeiro")
    consistencia_score = max(0, 100 - consistency_deductions)
    consistencia_just = "; ".join(consistency_notes) if consistency_notes else "sem inconsistências críticas detectadas"

    temporalidade_score = max(50, min(100, round(history_months / 36 * 100)))
    temporalidade_just = f"{history_months:.1f} meses de histórico disponível (ideal ≥ 36 meses)"

    granularidade_score = 100 if schema_ok else 60
    granularidade_just = "schema completo e validado" if schema_ok else "campos obrigatórios ausentes no schema"

    hard_pii = [d for d in pii_report.detections if d.pattern_type != "name_column"]
    if hard_pii:
        lgpd_score = 0
        lgpd_just = f"PII detectado ({len(hard_pii)} ocorrência(s)): {hard_pii[0].pattern_type} em {hard_pii[0].location}"
    elif pii_report.detections and not pii_report.dpa_confirmed:
        lgpd_score = 60
        lgpd_just = "nome de coluna sensível detectado; DPA não confirmado"
    elif pii_report.dpa_confirmed:
        lgpd_score = 80
        lgpd_just = "DPA confirmado; dados tratados sob acordo de processamento"
    else:
        lgpd_score = 100
        lgpd_just = "nenhum PII detectado nas extrações analisadas"

    scores = {
        "completude": (completude_score, completude_just),
        "consistencia": (consistencia_score, consistencia_just),
        "temporalidade": (temporalidade_score, temporalidade_just),
        "granularidade": (granularidade_score, granularidade_just),
        "lgpd_conformidade": (lgpd_score, lgpd_just),
    }

    dims: dict[str, QualityDimension] = {}
    for dim_name in _DIM_ORDER:
        score_val, just = scores[dim_name]
        if not just or just.strip() == "":
            raise ValueError(
                f"Justification for dimension '{dim_name}' of source '{source_name}' is empty — "
                "cannot generate scorecard. Provide a written justification before generating."
            )
        dims[dim_name] = QualityDimension(
            source_name=source_name,
            dimension=dim_name,
            score=float(score_val),
            weight=weights.get(dim_name, 0.20),
            justification=just,
        )
    return dims


def _composite(dims: dict[str, QualityDimension]) -> float:
    return round(sum(d.score * d.weight for d in dims.values()), 1)


def build(
    case_id: str,
    config: VerticalConfig,
    engagement: EngagementConfig,
    quality_report: dict,
    gate1: dict,
    pii_report: PiiCheckReport,
    source_names: list[str] | None = None,
    per_source_metrics: dict[str, dict] | None = None,
) -> ScorecardResult:
    """Build Entregável 2 (PDF scorecard + scorecard_full.json).

    Parameters
    ----------
    source_names:
        Override list of source names to score. Defaults to standard sources per vertical.
    """
    if source_names is None:
        if "ecommerce" in engagement.vertical:
            source_names = ["orders.csv", "esp_events.csv", "subscriptions.csv"]
        else:
            source_names = ["accounts.csv", "product_usage.csv", "leads.csv"]

    weights = engagement.dimension_weights
    source_results: list[ScorecardSourceResult] = []

    for sname in source_names:
        src_qr = {**quality_report, **(per_source_metrics or {}).get(sname, {})}
        dims = _derive_dimensions(sname, src_qr, gate1, pii_report, weights)
        comp = _composite(dims)
        source_results.append(
            ScorecardSourceResult(
                source_name=sname,
                dimensions=dims,
                composite_score=comp,
                status=_status(comp),
            )
        )

    engagement_composite = round(
        sum(sr.composite_score for sr in source_results) / len(source_results), 1
    ) if source_results else 0.0

    result = ScorecardResult(
        case_id=case_id,
        engagement=engagement,
        sources=source_results,
        engagement_composite=engagement_composite,
    )

    out_dir = Path(f"cases/{case_id}/outputs/diag001")
    out_dir.mkdir(parents=True, exist_ok=True)

    scorecard_data = {
        "case_id": case_id,
        "generated_at": result.generated_at,
        "engagement_date": engagement.engagement_date,
        "vertical": engagement.vertical,
        "composite_score": engagement_composite,
        "sources": [
            {
                "source_name": sr.source_name,
                "composite_score": sr.composite_score,
                "status": sr.status,
                "dimensions": {
                    dim_name: {
                        "score": dim.score,
                        "weight": dim.weight,
                        "justification": dim.justification,
                    }
                    for dim_name, dim in sr.dimensions.items()
                },
            }
            for sr in source_results
        ],
    }
    with open(out_dir / "scorecard_full.json", "w", encoding="utf-8") as f:
        json.dump(scorecard_data, f, indent=2, ensure_ascii=False)

    env = Environment(loader=FileSystemLoader(str(_TEMPLATES_DIR)), autoescape=False)
    template = env.get_template("02_scorecard.md.j2")
    rendered = template.render(engagement=engagement, config=config, scorecard=result)

    md_path = out_dir / "02_scorecard.md"
    md_path.write_text(rendered, encoding="utf-8")

    pdf_path = out_dir / "02_scorecard.pdf"
    compile_pdf(md_path, pdf_path)

    return result
