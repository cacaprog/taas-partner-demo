"""DIAG-001 deliverables pipeline — orchestrates all 5 formal deliverables."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from shared.generators.builders.diag001_handoff import build_brief
from shared.generators.builders.diag001_inventory import build as build_inventory
from shared.generators.builders.diag001_models import (
    DataSource,
    DeliverableManifest,
    EngagementConfig,
    FieldInfo,
)
from shared.generators.builders.diag001_pdf_utils import compile_pdf
from shared.generators.builders.diag001_pii_checker import check_pii
from shared.generators.builders.diag001_roadmap import build_pdf as build_roadmap, build_pptx
from shared.generators.builders.diag001_scorecard_pdf import build as build_scorecard
from shared.generators.builders.diag001_scorecard_xlsx import build as build_scorecard_xlsx
from shared.generators.builders.diag001_vertical_config import get_config
from shared.generators.builders.diag001_viability import build as build_viability
from shared.validators.gate1 import run_gate1


def run(
    case_id: str,
    vertical: str,
    engagement_config: dict | None = None,
) -> DeliverableManifest:
    """Generate all five DIAG-001 deliverables for a given case.

    Parameters
    ----------
    case_id:
        Unique case identifier matching an existing directory under cases/.
    vertical:
        ICP vertical. One of: "ecommerce-pet", "ecommerce-moda", "b2b-saas".
    engagement_config:
        Optional overrides for EngagementConfig (e.g., dimension_weights, dpa_confirmed).
    """
    config = get_config(vertical)

    defaults = dict(
        case_id=case_id,
        vertical=vertical,
        client_label=f"Cliente ({case_id})",
        declared_objective="A definir no onboarding",
        analyst="Cairo Cananéa",
        engagement_date=datetime.now().strftime("%Y-%m-%d"),
    )
    if engagement_config:
        defaults.update(engagement_config)
    engagement = EngagementConfig(**{k: v for k, v in defaults.items() if k in EngagementConfig.__dataclass_fields__})

    case_root = Path(f"cases/{case_id}")
    raw_dir = case_root / "data" / "raw"
    qa_dir = case_root / "qa"
    out_dir = case_root / "outputs" / "diag001"
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n[{case_id}] ── DIAG-001 Deliverables Pipeline ──")

    print(f"[{case_id}] Running Gate 1...")
    gate1_report = run_gate1(case_id, str(raw_dir))
    gate1_status = gate1_report["status"]
    if gate1_status == "BLOCKED":
        print(f"[{case_id}] Gate 1 BLOCKED — pipeline halted.")
        raise SystemExit(2)
    print(f"[{case_id}] Gate 1: {gate1_status}")

    print(f"[{case_id}] Running PII check...")
    pii_report = check_pii(raw_dir, engagement.dpa_confirmed, case_id=case_id)
    if not pii_report.passed:
        print(f"[{case_id}] PII check FAILED — pipeline halted.")
        print(f"  Detections: {[d.pattern_type + ' @ ' + d.location for d in pii_report.detections]}")
        raise SystemExit(2)
    print(f"[{case_id}] PII check: PASSED")

    quality_json = qa_dir / "quality_report.json"
    if quality_json.exists():
        with open(quality_json, encoding="utf-8") as f:
            quality_report = json.load(f)
    else:
        print(f"[{case_id}] quality_report.json not found — running diag001 pipeline first...")
        from shared.pipeline.diag001 import run as run_diag001
        run_diag001(case_id=case_id, vertical=vertical)
        with open(quality_json, encoding="utf-8") as f:
            quality_report = json.load(f)

    sources = _build_sources_from_quality(case_id, vertical, quality_report)

    print(f"[{case_id}] Building Entregável 1 — Data Inventory Report...")
    build_inventory(case_id, config, engagement, sources)

    print(f"[{case_id}] Building Entregável 2 — Data Quality Scorecard...")
    per_source_metrics = _compute_per_source_metrics(raw_dir, vertical)
    scorecard_result = build_scorecard(
        case_id, config, engagement, quality_report, gate1_report, pii_report,
        per_source_metrics=per_source_metrics,
    )
    xlsx_path = out_dir / "02_scorecard.xlsx"
    build_scorecard_xlsx(scorecard_result, xlsx_path)

    print(f"[{case_id}] Building Entregável 3 — Viability Assessment...")
    viability_result = build_viability(case_id, config, engagement, quality_report)

    print(f"[{case_id}] Building Entregável 4 — Gap Analysis & Roadmap...")
    roadmap_result = build_roadmap(case_id, config, engagement, viability_result)
    pptx_path = out_dir / "04_roadmap.pptx"
    build_pptx(roadmap_result, pptx_path)

    print(f"[{case_id}] Building Entregável 5 — Handoff Brief...")
    build_brief(case_id, config, engagement)

    print(f"[{case_id}] Assembling master PDF...")
    master_pdf = _assemble_master_pdf(case_id, out_dir)

    manifest = DeliverableManifest(
        case_id=case_id,
        generated_at=datetime.now().isoformat(),
        deliverable_01_pdf=out_dir / "01_inventory_report.pdf" if (out_dir / "01_inventory_report.pdf").exists() else None,
        deliverable_02_pdf=out_dir / "02_scorecard.pdf" if (out_dir / "02_scorecard.pdf").exists() else None,
        deliverable_02_xlsx=xlsx_path if xlsx_path.exists() else None,
        deliverable_04_pptx=pptx_path if pptx_path.exists() else None,
        deliverable_05_brief_pdf=out_dir / "05_handoff_brief.pdf" if (out_dir / "05_handoff_brief.pdf").exists() else None,
        master_pdf=master_pdf if master_pdf and master_pdf.exists() else None,
        pii_check_passed=pii_report.passed,
        gate1_status=gate1_status,
    )

    def _diag_artifact(role: str, path: Path | None) -> dict | None:
        if path is None or not path.exists():
            return None
        return {"role": role, "path": str(path.relative_to(case_root)), "size_bytes": path.stat().st_size}

    manifest_data = {
        "case_id": case_id,
        "task_id": "DIAG-001",
        "schema_version": "1.0",
        "generated_at": manifest.generated_at,
        "gate_status": {"gate1": gate1_status, "gate4": "N/A"},
        "artifacts": [a for a in [
            _diag_artifact("inventory_report_pdf", out_dir / "01_inventory_report.pdf"),
            _diag_artifact("scorecard_pdf", out_dir / "02_scorecard.pdf"),
            _diag_artifact("scorecard_xlsx", out_dir / "02_scorecard.xlsx"),
            _diag_artifact("roadmap_pptx", out_dir / "04_roadmap.pptx"),
            _diag_artifact("handoff_brief_pdf", out_dir / "05_handoff_brief.pdf"),
            _diag_artifact("master_pdf", out_dir / "diag001_master.pdf"),
        ] if a is not None],
    }
    with open(out_dir / "manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2, ensure_ascii=False)

    _print_summary(case_id, manifest)
    return manifest


def _compute_per_source_metrics(raw_dir: Path, vertical: str) -> dict[str, dict]:
    """Compute fill rates and history length per raw CSV file.

    Returns a dict mapping source filename to its own quality metrics dict,
    suitable for merging into quality_report before calling build_scorecard.
    """
    import pandas as pd

    if "ecommerce" in vertical:
        source_files = ["orders.csv", "esp_events.csv", "subscriptions.csv"]
        id_col_map = {
            "orders.csv":        "customer_id",
            "esp_events.csv":    "channel_source",
            "subscriptions.csv": "customer_id",
        }
        fill_key_map = {
            "orders.csv":        "customer_id_fill_rate",
            "esp_events.csv":    "channel_source_fill_rate",
            "subscriptions.csv": "customer_id_fill_rate",
        }
    else:
        source_files = ["accounts.csv", "product_usage.csv", "leads.csv"]
        id_col_map = {
            "accounts.csv":      "account_id",
            "product_usage.csv": "account_id",
            "leads.csv":         "lead_id",
        }
        fill_key_map = {
            "accounts.csv":      "customer_id_fill_rate",
            "product_usage.csv": "channel_source_fill_rate",
            "leads.csv":         "channel_source_fill_rate",
        }

    result: dict[str, dict] = {}
    for fname in source_files:
        fpath = raw_dir / fname
        if not fpath.exists():
            result[fname] = {}
            continue
        try:
            df = pd.read_csv(fpath, nrows=5000)
            id_col = id_col_map.get(fname, "")
            fill_rate = float(df[id_col].notna().mean()) if id_col in df.columns else 0.80

            date_cols = [c for c in df.columns if "date" in c.lower() or "created" in c.lower()]
            history_months = 18.0
            if date_cols:
                try:
                    dates = pd.to_datetime(df[date_cols[0]], errors="coerce").dropna()
                    if len(dates) > 0:
                        span_days = (dates.max() - dates.min()).days
                        history_months = round(span_days / 30.4, 1)
                except Exception:
                    pass

            result[fname] = {
                fill_key_map.get(fname, "customer_id_fill_rate"): round(fill_rate, 4),
                "history_months": history_months,
            }
        except Exception:
            result[fname] = {}

    return result


def _build_sources_from_quality(case_id: str, vertical: str, qr: dict) -> list[DataSource]:
    customer_fill = float(qr.get("customer_id_fill_rate", 0.80))
    channel_fill = float(qr.get("channel_source_fill_rate", 0.80))
    history = float(qr.get("history_months", 18.0))
    rows = int(qr.get("total_rows", 0))

    if "ecommerce" in vertical:
        return [
            DataSource(
                source_name="orders.csv",
                system_type="transactional",
                data_format="CSV",
                estimated_rows=rows,
                update_frequency="daily",
                history_months=history,
                fields=[
                    FieldInfo("customer_id", "string", customer_fill, True),
                    FieldInfo("order_date", "datetime", 1.0, True),
                    FieldInfo("gmv", "float", float(qr.get("gmv_positive_rate", 1.0)), True),
                    FieldInfo("channel_source", "string", channel_fill, True),
                ],
            ),
        ]
    else:
        return [
            DataSource(
                source_name="accounts.csv",
                system_type="CRM",
                data_format="CSV",
                estimated_rows=rows,
                update_frequency="daily",
                history_months=history,
                fields=[
                    FieldInfo("account_id", "string", customer_fill, True),
                    FieldInfo("mrr", "float", 0.98, True),
                    FieldInfo("contract_start", "datetime", 1.0, True),
                ],
            ),
        ]


def _assemble_master_pdf(case_id: str, out_dir: Path) -> Path | None:
    md_files = [
        out_dir / "01_inventory_report.md",
        out_dir / "02_scorecard.md",
        out_dir / "03_viability.md",
        out_dir / "04_roadmap.md",
        out_dir / "05_handoff_brief.md",
    ]
    existing = [p for p in md_files if p.exists()]
    if not existing:
        return None

    separator = "\n\n---\n\n"
    combined = separator.join(p.read_text(encoding="utf-8") for p in existing)
    master_md = out_dir / "diag001_master.md"
    master_md.write_text(combined, encoding="utf-8")

    master_pdf = out_dir / "diag001_master.pdf"
    compile_pdf(master_md, master_pdf)
    return master_pdf


def _print_summary(case_id: str, manifest: DeliverableManifest) -> None:
    print(f"\n[{case_id}] ── Deliverables Summary ──")
    files = [
        ("Entregável 1 PDF", manifest.deliverable_01_pdf),
        ("Entregável 2 PDF", manifest.deliverable_02_pdf),
        ("Entregável 2 XLSX", manifest.deliverable_02_xlsx),
        ("Entregável 4 PPTX", manifest.deliverable_04_pptx),
        ("Entregável 5 PDF", manifest.deliverable_05_brief_pdf),
        ("Master PDF", manifest.master_pdf),
    ]
    for label, path in files:
        status = "✅" if path and path.exists() else "⚠️ (MD only or skipped)"
        print(f"  {status} {label}: {path.name if path else 'N/A'}")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate DIAG-001 deliverables for a Design Partner case")
    parser.add_argument("--case", required=True, help="Case ID (e.g., dp-saas-001)")
    parser.add_argument("--vertical", required=True, choices=["ecommerce-pet", "ecommerce-moda", "b2b-saas"])
    parser.add_argument("--dpa-confirmed", action="store_true", help="Data Processing Agreement confirmed")
    parser.add_argument("--client-label", default=None)
    parser.add_argument("--objective", default=None)
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    overrides: dict = {}
    if args.dpa_confirmed:
        overrides["dpa_confirmed"] = True
    if args.client_label:
        overrides["client_label"] = args.client_label
    if args.objective:
        overrides["declared_objective"] = args.objective
    run(case_id=args.case, vertical=args.vertical, engagement_config=overrides or None)
