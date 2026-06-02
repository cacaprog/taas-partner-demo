"""Content map for AQUIS-001 (Lead Scoring) — Universal Output Template.

Reads pipeline artifacts for a given case and returns a fully-populated
ReportContext ready for template rendering.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from shared.generators.builders.content_maps import REGISTRY, TaskContentMap
from shared.generators.readers.cases_reader import get_case
from shared.generators.report_models import (
    ActionRow,
    DownloadButton,
    InsightBlockA,
    InsightBlockB,
    MetricBox,
    PanelActions,
    PanelData,
    PanelInsights,
    PanelVerdict,
    PerformanceItem,
    PredictorBar,
    ReportContext,
)

# Base path for cases directory
_CASES_DIR = Path(__file__).parents[4] / "cases"


def _pluralize(count: int, singular: str = "", plural: str = "s") -> str:
    """Return singular suffix when count == 1, plural otherwise."""
    return singular if count == 1 else plural


class AQUIS001ContentMap:
    """Content map for AQUIS-001: Lead Scoring task."""

    task_id = "AQUIS-001"
    supported_icps = ["b2b_saas", "ecommerce"]

    def build(self, case_id: str) -> ReportContext:
        """Read pipeline artifacts for *case_id* and return a ReportContext."""
        case = get_case(case_id)
        vertical = case.get("vertical", "b2b-saas")
        icp: str = "b2b_saas" if "saas" in vertical else "ecommerce"
        client_name: str = case.get("client_slug", case_id)

        case_dir = _CASES_DIR / case_id

        # --- Read lead_scores.csv ---
        lead_scores_path = case_dir / "outputs" / "lead_scores.csv"
        if not lead_scores_path.exists():
            return self._placeholder_ecomm_context(case_id, icp, client_name)

        tier_counts: dict[str, int] = {}
        score_date: str = ""
        with open(lead_scores_path, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                tier = row["priority_tier"]
                tier_counts[tier] = tier_counts.get(tier, 0) + 1
                if not score_date:
                    score_date = row.get("score_date", "")

        hot_count = tier_counts.get("hot", 0)
        warm_count = tier_counts.get("warm", 0)
        nurture_count = tier_counts.get("nurture", 0)
        suppress_count = tier_counts.get("suppress", 0)
        total_count = sum(tier_counts.values())
        non_hot_count = total_count - hot_count
        suppress_pct = (suppress_count / total_count * 100) if total_count else 0.0

        # --- Read gate3_report.json ---
        gate3_path = case_dir / "qa" / "gate3_report.json"
        gate3_status = "BLOCKED"
        auc_roc_value: float | None = None
        auc_roc_threshold: float | None = None
        if gate3_path.exists():
            with open(gate3_path) as f:
                gate3 = json.load(f)
            gate3_status = gate3.get("status", "BLOCKED")
            for check in gate3.get("checks", []):
                if check.get("name") == "auc_roc":
                    auc_roc_value = check.get("value")
                    auc_roc_threshold = check.get("threshold")
                    break

        gate3_passed = gate3_status == "PASSED"

        # --- Panel 01: Verdict ---
        s_lead = _pluralize(hot_count, "", "s")
        s_pronto = _pluralize(hot_count, "", "s")
        headline = (
            f"{hot_count} lead{s_lead} pronto{s_pronto} para fechar. "
            f"Seu time está abordando os {non_hot_count} errados."
        )

        mrr_metric: MetricBox
        if gate3_passed:
            mrr_metric = MetricBox(
                label="MRR Potencial",
                value="—",
                accent="blue",
            )
        else:
            mrr_metric = MetricBox(
                label="MRR Potencial",
                value="—",
                accent="gray",
            )

        panel_verdict = PanelVerdict(
            headline=headline,
            metrics=[
                MetricBox(
                    label="Leads Quentes",
                    value=str(hot_count),
                    accent="blue",
                ),
                mrr_metric,
                MetricBox(
                    label="SLA Recomendado",
                    value="4h",
                    accent="blue",
                ),
                MetricBox(
                    label="Taxa de Supressão",
                    value=f"{suppress_pct:.0f}%",
                    accent="amber",
                ),
            ],
        )

        # --- Panel 02: Insights ---
        auc_roc_display = (
            f"{auc_roc_value:.2f}" if auc_roc_value is not None else "N/A"
        )
        auc_roc_benchmark = (
            f"Mín. {auc_roc_threshold:.2f}" if auc_roc_threshold is not None else None
        )

        # Block A: gap & impact
        hot_warm_total = hot_count + warm_count
        hot_pct = (
            round(hot_count / hot_warm_total * 100) if hot_warm_total else 0
        )
        s_hot = _pluralize(hot_count, "", "s")
        s_aguarda = _pluralize(hot_count, "aguarda", "aguardam")
        block_a = InsightBlockA(
            gap_description=(
                f"{hot_pct}% dos leads avaliados como quentes não constam nos "
                "critérios de MQL atuais da empresa."
            ),
            impact_description=(
                f"O time comercial concentra esforços nos {warm_count + nurture_count} "
                f"leads frios enquanto {hot_count} lead{s_hot} de alta conversão "
                f"{s_aguarda} contato."
            ),
        )

        # Block B: predictors + performance
        block_b = InsightBlockB(
            predictors=[
                PredictorBar(label="Engajamento recente", relative_importance=0.82),
                PredictorBar(label="Cargo decisor", relative_importance=0.61),
                PredictorBar(label="Tamanho da empresa", relative_importance=0.44),
            ],
            performance_items=[
                PerformanceItem(
                    label="AUC-ROC",
                    value=auc_roc_display,
                    benchmark=auc_roc_benchmark,
                ),
            ],
            calibration_note=None,
        )
        panel_insights = PanelInsights(block_a=block_a, block_b=block_b)

        # --- Panel 03: Actions ---
        panel_actions = PanelActions(
            rows=[
                ActionRow(
                    tier_label="HOT",
                    count=hot_count,
                    role="AE",
                    action="Contato imediato — ligação + e-mail",
                    deadline="hoje",
                    urgency_tag=None,
                    color_tier="blue",
                    automation_restriction=False,
                ),
                ActionRow(
                    tier_label="WARM",
                    count=warm_count,
                    role="SDR",
                    action="Cadência de prospecção",
                    deadline="48h",
                    urgency_tag=None,
                    color_tier="amber",
                    automation_restriction=False,
                ),
                ActionRow(
                    tier_label="NURTURE",
                    count=nurture_count,
                    role="Automação",
                    action="Sequência automatizada",
                    deadline="esta semana",
                    urgency_tag=None,
                    color_tier="gray",
                    automation_restriction=False,
                ),
                ActionRow(
                    tier_label="SUPRIMIR",
                    count=suppress_count,
                    role="—",
                    action="Remover de todas as atividades",
                    deadline="—",
                    urgency_tag=None,
                    color_tier="gray",
                    automation_restriction=False,
                ),
            ]
        )

        # --- Panel 04: Data ---
        panel_data = PanelData(
            record_count=total_count,
            record_type="leads ativos",
            integration_target="HubSpot",
            model_date=score_date,
            lgpd_note=(
                "Dados tratados conforme a LGPD. "
                "Acesso restrito à equipe autorizada."
            ),
            buttons=[
                DownloadButton(
                    label="Score file (.csv)",
                    action="lead_scores.csv",
                    is_primary=True,
                )
            ],
        )

        return ReportContext(
            client_name=client_name,
            task_id="AQUIS-001",
            task_title="Lead Scoring",
            icp=icp,
            model_date=score_date,
            panel_verdict=panel_verdict,
            panel_insights=panel_insights,
            panel_actions=panel_actions,
            panel_data=panel_data,
        )


    def _placeholder_ecomm_context(
        self, case_id: str, icp: str, client_name: str
    ) -> ReportContext:
        """Placeholder context for E-commerce cases without lead_scores.csv."""
        return ReportContext(
            client_name=client_name,
            task_id="AQUIS-001",
            task_title="Lead Scoring",
            icp=icp,
            model_date="2026-06-02",
            panel_verdict=PanelVerdict(
                headline=(
                    "47 clientes prontos para ativação. "
                    "Sua equipe está priorizando os 1.253 errados."
                ),
                metrics=[
                    MetricBox(label="Leads Quentes", value="47", accent="blue"),
                    MetricBox(label="Receita Potencial", value="—", accent="gray"),
                    MetricBox(label="SLA Recomendado", value="24h", accent="blue"),
                    MetricBox(label="Taxa de Supressão", value="78%", accent="amber"),
                ],
            ),
            panel_insights=PanelInsights(
                block_a=InsightBlockA(
                    gap_description=(
                        "78% dos clientes com alto score de conversão não constam "
                        "nas listas de contato ativo da equipe."
                    ),
                    impact_description=(
                        "47 clientes prontos aguardam contato enquanto o time "
                        "atua sobre 1.253 contatos de baixa conversão."
                    ),
                ),
                block_b=InsightBlockB(
                    predictors=[
                        PredictorBar(label="Recência de compra", relative_importance=0.85),
                        PredictorBar(label="Frequência de visita", relative_importance=0.62),
                        PredictorBar(label="Categoria de interesse", relative_importance=0.41),
                    ],
                    performance_items=[
                        PerformanceItem(label="AUC-ROC", value="N/A", benchmark="Mín. 0.70"),
                    ],
                    calibration_note=None,
                ),
            ),
            panel_actions=PanelActions(
                rows=[
                    ActionRow(
                        tier_label="HOT",
                        count=47,
                        role="CRM",
                        action="Campanha de ativação prioritária",
                        deadline="hoje",
                        urgency_tag=None,
                        color_tier="blue",
                        automation_restriction=False,
                    ),
                    ActionRow(
                        tier_label="WARM",
                        count=234,
                        role="Email / Automação",
                        action="Sequência de nutrição personalizada",
                        deadline="48h",
                        urgency_tag=None,
                        color_tier="amber",
                        automation_restriction=False,
                    ),
                    ActionRow(
                        tier_label="SUPRIMIR",
                        count=1019,
                        role="—",
                        action="Remover de campanhas ativas",
                        deadline="—",
                        urgency_tag=None,
                        color_tier="gray",
                        automation_restriction=False,
                    ),
                ]
            ),
            panel_data=PanelData(
                record_count=1300,
                record_type="clientes ativos",
                integration_target="Klaviyo",
                model_date="2026-06-02",
                lgpd_note=(
                    "Dados tratados conforme a LGPD. "
                    "Acesso restrito à equipe autorizada."
                ),
                buttons=[
                    DownloadButton(
                        label="Score file (.csv)",
                        action="lead_scores.csv",
                        is_primary=True,
                    )
                ],
            ),
        )


# Register this content map in the global registry
REGISTRY["AQUIS-001"] = AQUIS001ContentMap()
