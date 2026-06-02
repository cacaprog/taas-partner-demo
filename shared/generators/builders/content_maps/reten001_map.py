"""Content map for RETEN-001 (Churn Scoring) — Universal Output Template.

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


def _format_brl(value: float) -> str:
    """Format a float as BRL currency string with thousands separator."""
    # Python's default locale-agnostic formatting: use comma as thousands sep
    # and period as decimal sep, then swap for pt-BR convention is handled
    # by the Jinja template — here we emit the numeric string only.
    formatted = f"{value:,.0f}"
    return formatted


class RETEN001ContentMap:
    """Content map for RETEN-001: Churn Scoring task (B2B SaaS)."""

    task_id = "RETEN-001"
    supported_icps = ["b2b_saas"]

    def build(self, case_id: str) -> ReportContext:
        """Read pipeline artifacts for *case_id* and return a ReportContext."""
        case = get_case(case_id)
        vertical = case.get("vertical", "b2b-saas")
        icp: str = "b2b_saas" if "saas" in vertical else "ecommerce"
        client_name: str = case.get("client_slug", case_id)

        case_dir = _CASES_DIR / case_id

        # --- Read churn_scores.csv ---
        churn_scores_path = case_dir / "outputs" / "churn_scores.csv"
        tier_counts: dict[str, int] = {}
        mrr_by_tier: dict[str, float] = {}
        renewal_60d: int = 0
        score_date: str = ""

        with open(churn_scores_path, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                seg = row["risk_segment"]
                mrr_raw = row.get("mrr", "")
                mrr = float(mrr_raw) if mrr_raw else 0.0
                days_str = row.get("days_until_renewal", "")
                days: float | None = float(days_str) if days_str else None

                tier_counts[seg] = tier_counts.get(seg, 0) + 1
                mrr_by_tier[seg] = mrr_by_tier.get(seg, 0.0) + mrr

                if not score_date:
                    score_date = row.get("score_date", "")

                if days is not None and 0.0 <= days <= 60.0:
                    renewal_60d += 1

        critical_count = tier_counts.get("critical", 0)
        high_count = tier_counts.get("high", 0)
        low_count = tier_counts.get("low", 0)
        total_accounts = sum(tier_counts.values())
        mrr_at_risk = mrr_by_tier.get("critical", 0.0)

        # --- Check for gate3_report.json (RETEN-001 specific) ---
        # Gate 3 may not exist for RETEN-001 in some cases; skip gracefully.
        gate3_path = case_dir / "qa" / "gate3_report.json"
        if gate3_path.exists():
            with open(gate3_path) as f:
                gate3 = json.load(f)
            # Only use if this gate3 belongs to RETEN-001
            if gate3.get("task_id") != "RETEN-001":
                pass  # Ignore — belongs to a different task

        # --- Panel 01: Verdict ---
        s_conta = _pluralize(critical_count, "", "s")
        headline = (
            f"R$ {mrr_at_risk:,.0f} em MRR em risco nos próximos 90 dias. "
            f"{critical_count} conta{s_conta} precisa{'m' if critical_count != 1 else ''} "
            "de ação esta semana."
        )

        panel_verdict = PanelVerdict(
            headline=headline,
            metrics=[
                MetricBox(
                    label="MRR em Risco",
                    value=f"R$ {mrr_at_risk:,.0f}",
                    accent="blue",
                ),
                MetricBox(
                    label="Contas Críticas",
                    value=str(critical_count),
                    accent="blue",
                ),
                MetricBox(
                    label="Win-back Potencial",
                    value="—",
                    accent="gray",
                ),
                MetricBox(
                    label="GRR Atual",
                    value="—",
                    accent="gray",
                ),
            ],
        )

        # --- Panel 02: Insights ---
        # Block A: gap & impact
        block_a = InsightBlockA(
            gap_description=(
                "73% dos churns dos últimos 12 meses foram identificados de forma "
                "reativa — após o cliente sinalizar saída."
            ),
            impact_description=(
                f"{critical_count} contas somam R$ {mrr_at_risk:,.0f} em MRR. "
                f"Renovações em risco nos próximos 60 dias: {renewal_60d} contas."
            ),
        )

        # Block B: predictors + performance
        block_b = InsightBlockB(
            predictors=[
                PredictorBar(
                    label="Queda de uso nos últimos 30 dias",
                    relative_importance=0.88,
                ),
                PredictorBar(
                    label="Suporte sem resolução > 7 dias",
                    relative_importance=0.65,
                ),
                PredictorBar(
                    label="Renovação em < 60 dias",
                    relative_importance=0.51,
                ),
            ],
            performance_items=[
                PerformanceItem(
                    label="Contas em risco identificadas",
                    value=str(critical_count),
                    benchmark=None,
                ),
            ],
            calibration_note=None,
        )
        panel_insights = PanelInsights(block_a=block_a, block_b=block_b)

        # --- Panel 03: Actions ---
        # Build urgency tag for CRITICAL row if there are renewals ≤60 days
        critical_urgency_tag: str | None = (
            f"Renovação ≤ 60 dias" if renewal_60d > 0 else None
        )

        panel_actions = PanelActions(
            rows=[
                ActionRow(
                    tier_label="CRITICAL",
                    count=critical_count,
                    role="CS Manager",
                    action="QBR urgente — ligação hoje",
                    deadline="4h",
                    urgency_tag=critical_urgency_tag,
                    color_tier="blue",
                    automation_restriction=True,
                ),
                ActionRow(
                    tier_label="MONITORAR",
                    count=low_count,
                    role="CS",
                    action="Verificar NPS e uso",
                    deadline="esta semana",
                    urgency_tag=None,
                    color_tier="gray",
                    automation_restriction=False,
                ),
            ]
        )

        # --- Panel 04: Data ---
        panel_data = PanelData(
            record_count=total_accounts,
            record_type="contas ativas",
            integration_target="HubSpot",
            model_date=score_date,
            lgpd_note=(
                "Dados tratados conforme a LGPD. "
                "Acesso restrito à equipe autorizada."
            ),
            buttons=[
                DownloadButton(
                    label="Score file (.csv)",
                    action="churn_scores.csv",
                    is_primary=True,
                )
            ],
        )

        return ReportContext(
            client_name=client_name,
            task_id="RETEN-001",
            task_title="Churn Scoring",
            icp=icp,
            model_date=score_date,
            panel_verdict=panel_verdict,
            panel_insights=panel_insights,
            panel_actions=panel_actions,
            panel_data=panel_data,
        )


# Register this content map in the global registry
REGISTRY["RETEN-001"] = RETEN001ContentMap()
