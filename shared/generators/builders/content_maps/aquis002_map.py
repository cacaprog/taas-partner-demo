"""Content map for AQUIS-002 (Cohort Analysis por Canal) — Universal Output Template.

Reads pipeline artifacts for a given case and returns a fully-populated
ReportContext ready for template rendering.
"""

from __future__ import annotations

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

# Base path for cases directory — same depth as aquis001_map.py
_CASES_DIR = Path(__file__).parents[4] / "cases"

_PLACEHOLDER_DATE = "2026-06-02"


class AQUIS002ContentMap:
    """Content map for AQUIS-002: Cohort Analysis por Canal task."""

    task_id = "AQUIS-002"
    supported_icps = ["b2b_saas", "ecommerce"]

    def build(self, case_id: str) -> ReportContext:
        """Read pipeline artifacts for *case_id* and return a ReportContext."""
        channel_file = _CASES_DIR / case_id / "outputs" / "channel_ranking.csv"

        if not channel_file.exists():
            return self._placeholder_context(case_id)

        import pandas as pd  # noqa: PLC0415 — deferred to avoid hard dependency

        df = pd.read_csv(channel_file).sort_values("rank").reset_index(drop=True)

        case = get_case(case_id)
        vertical = case.get("vertical", "b2b-saas")
        icp: str = "b2b_saas" if "saas" in vertical else "ecommerce"
        client_name: str = case.get("client_slug", case_id)

        best = df.iloc[0]   # rank 1 — highest quality_score
        worst = df.iloc[-1]  # lowest rank

        # Budget concentrated in the two bottom-ranked channels
        bottom_2 = df.tail(2)
        budget_in_underperforming: float = bottom_2["total_revenue"].sum()

        # LTV gap between best and worst channel
        ltv_gap: float = float(best["avg_ltv"]) - float(worst["avg_ltv"])

        headline = (
            f"{str(best['channel']).title()} gera o maior LTV (R$ {float(best['avg_ltv']):,.0f}). "
            f"R$ {budget_in_underperforming:,.0f} em verba concentrada nos canais de menor retorno."
        )

        # --- Panel 01: Verdict ---
        panel_verdict = PanelVerdict(
            headline=headline,
            metrics=[
                MetricBox(label="Canal Líder por LTV", value=str(best["channel"]).title(), accent="blue"),
                MetricBox(label="Gap LTV Melhor/Pior", value=f"R$ {ltv_gap:,.0f}", accent="amber"),
                MetricBox(
                    label="Verba em Canais Fracos",
                    value=f"R$ {budget_in_underperforming:,.0f}",
                    accent="amber",
                ),
                MetricBox(label="Canais Analisados", value=str(len(df)), accent="neutral"),
            ],
        )

        # --- Panel 02: Insights ---
        top3 = df.head(3)
        predictors = [
            PredictorBar(
                label=str(r["channel"]).title(),
                relative_importance=float(r["quality_score"]),
            )
            for _, r in top3.iterrows()
        ]
        perf_items = [
            PerformanceItem(
                label=f"Retenção D90 — {str(best['channel']).title()}",
                value=f"{float(best['retention_d90']):.0%}",
                benchmark=None,
            ),
            PerformanceItem(
                label=f"Clientes — {str(best['channel']).title()}",
                value=str(int(best["n_customers"])),
                benchmark=None,
            ),
        ]

        ltv_pct_gap = (
            (float(best["avg_ltv"]) - float(worst["avg_ltv"])) / float(worst["avg_ltv"]) * 100
            if float(worst["avg_ltv"]) > 0
            else 0.0
        )

        panel_insights = PanelInsights(
            block_a=InsightBlockA(
                gap_description=(
                    f"Budget concentrado em {str(worst['channel']).title()} (rank {int(worst['rank'])}) "
                    f"gera LTV {ltv_pct_gap:.0f}% menor que o canal líder."
                ),
                impact_description=(
                    f"R$ {budget_in_underperforming:,.0f} em verba alocada nos canais de menor qualidade."
                ),
            ),
            block_b=InsightBlockB(
                predictors=predictors,
                performance_items=perf_items,
                calibration_note=None,
            ),
        )

        # --- Panel 03: Actions ---
        rows: list[ActionRow] = []
        for _, r in df.iterrows():
            rank = int(r["rank"])
            channel_title = str(r["channel"]).title()
            if rank <= 2:
                color: str = "blue"
                tier = "ESCALAR"
                action = f"Aumentar investimento em {channel_title}"
                deadline = "próximo ciclo"
            elif rank <= 5:
                color = "amber"
                tier = "MANTER"
                action = f"Manter budget em {channel_title}"
                deadline = "avaliar em 90 dias"
            else:
                color = "gray"
                tier = "REDUZIR"
                action = f"Reduzir verba de {channel_title}"
                deadline = "próximo ciclo"
            rows.append(
                ActionRow(
                    tier_label=tier,
                    count=int(r["n_customers"]),
                    role="Marketing",
                    action=action,
                    deadline=deadline,
                    color_tier=color,  # type: ignore[arg-type]
                    urgency_tag=None,
                    automation_restriction=False,
                )
            )
        rows = rows[:4]  # max 4

        panel_actions = PanelActions(rows=rows)

        # --- Panel 04: Data ---
        model_date: str = (
            str(df["score_date"].iloc[0]) if "score_date" in df.columns else _PLACEHOLDER_DATE
        )
        panel_data = PanelData(
            record_count=int(df["n_customers"].sum()),
            record_type="clientes com atribuição",
            integration_target="Google Analytics / Meta Ads",
            model_date=model_date,
            lgpd_note="Dados tratados conforme a LGPD. Acesso restrito à equipe autorizada.",
            buttons=[
                DownloadButton(
                    label="Curvas de Coorte (.pdf)",
                    action="aquis002/01_cohort_curves.pdf",
                    is_primary=True,
                ),
                DownloadButton(
                    label="Tabela LTV (.xlsx)",
                    action="aquis002/02_ltv_payback.xlsx",
                    is_primary=False,
                ),
                DownloadButton(
                    label="Matriz de Budget (.pdf)",
                    action="aquis002/03_budget_matrix.pdf",
                    is_primary=False,
                ),
            ],
        )

        return ReportContext(
            client_name=client_name,
            task_id="AQUIS-002",
            task_title="Canais de Aquisição",
            icp=icp,
            model_date=model_date,
            panel_verdict=panel_verdict,
            panel_insights=panel_insights,
            panel_actions=panel_actions,
            panel_data=panel_data,
        )

    def _placeholder_context(self, case_id: str) -> ReportContext:
        """Return a minimal valid placeholder for cases without AQUIS-002 data."""
        case = get_case(case_id)
        vertical = case.get("vertical", "b2b-saas")
        icp: str = "b2b_saas" if "saas" in vertical else "ecommerce"
        client_name: str = case.get("client_slug", case_id)

        headline = (
            "Dados de atribuição por canal ainda não disponíveis para este caso. "
            "Configure a integração de analytics para ativar este relatório."
        )
        panel_verdict = PanelVerdict(
            headline=headline,
            metrics=[
                MetricBox(label="Canal Líder por LTV", value="—", accent="gray"),
                MetricBox(label="Gap LTV Melhor/Pior", value="—", accent="gray"),
                MetricBox(label="Verba em Canais Fracos", value="—", accent="gray"),
                MetricBox(label="Canais Analisados", value="—", accent="gray"),
            ],
        )
        panel_insights = PanelInsights(
            block_a=InsightBlockA(
                gap_description="Dados de canal não disponíveis para análise de coorte.",
                impact_description="Integre Google Analytics ou Meta Ads para habilitar este relatório.",
            ),
            block_b=InsightBlockB(predictors=[], performance_items=[], calibration_note=None),
        )
        panel_actions = PanelActions(
            rows=[
                ActionRow(
                    tier_label="PENDENTE",
                    count=None,
                    role="Engenharia",
                    action="Configurar integração de analytics para coleta de dados de canal",
                    deadline="—",
                    color_tier="gray",
                    urgency_tag=None,
                    automation_restriction=False,
                )
            ]
        )
        panel_data = PanelData(
            record_count=0,
            record_type="clientes com atribuição",
            integration_target="Google Analytics / Meta Ads",
            model_date=_PLACEHOLDER_DATE,
            lgpd_note="Dados tratados conforme a LGPD. Acesso restrito à equipe autorizada.",
            buttons=[
                DownloadButton(
                    label="Curvas de Coorte (.pdf)",
                    action="aquis002/01_cohort_curves.pdf",
                    is_primary=True,
                ),
            ],
        )
        return ReportContext(
            client_name=client_name,
            task_id="AQUIS-002",
            task_title="Canais de Aquisição",
            icp=icp,
            model_date=_PLACEHOLDER_DATE,
            panel_verdict=panel_verdict,
            panel_insights=panel_insights,
            panel_actions=panel_actions,
            panel_data=panel_data,
        )


# Register this content map in the global registry
REGISTRY["AQUIS-002"] = AQUIS002ContentMap()
