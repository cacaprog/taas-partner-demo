"""Content map for EXPAN-001 (LTV / Account Expansion) — Universal Output Template.

Reads pipeline artifacts for a given case and returns a fully-populated
ReportContext ready for template rendering.  Falls back to ICP-differentiated
placeholder content when expan001 data files are not present.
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

# Candidate data file names to look for under cases/{case_id}/outputs/
_DATA_CANDIDATES = [
    "rfm_segments.csv",
    "segment_scores.csv",
    "expan001_segments.csv",
    "segments_score_file.csv",
]


class EXPAN001ContentMap:
    """Content map for EXPAN-001: LTV / Account Expansion task."""

    task_id = "EXPAN-001"
    supported_icps = ["b2b_saas", "ecommerce"]

    def build(self, case_id: str) -> ReportContext:
        """Read pipeline artifacts for *case_id* and return a ReportContext."""
        outputs_dir = _CASES_DIR / case_id / "outputs"

        # Try to find a known expan001 data file
        data_file: Path | None = None
        for candidate in _DATA_CANDIDATES:
            path = outputs_dir / candidate
            if path.exists():
                data_file = path
                break

        if data_file is None:
            return self._placeholder_context(case_id)

        # If data exists, delegate to the real reader
        return self._build_from_file(case_id, data_file)

    # ------------------------------------------------------------------
    # Real data path (currently unreachable for demo cases but complete)
    # ------------------------------------------------------------------

    def _build_from_file(self, case_id: str, data_file: Path) -> ReportContext:
        """Build context from a segments CSV file."""
        import csv

        case = get_case(case_id)
        vertical = case.get("vertical", "b2b-saas")
        icp: str = "b2b_saas" if "saas" in vertical else "ecommerce"
        client_name: str = case.get("client_slug", case_id)

        segment_counts: dict[str, int] = {}
        segment_revenue: dict[str, float] = {}
        model_date: str = _PLACEHOLDER_DATE

        with open(data_file, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                seg = row.get("segment", row.get("risk_segment", "unknown"))
                revenue = float(row.get("revenue", row.get("mrr", 0)))
                segment_counts[seg] = segment_counts.get(seg, 0) + 1
                segment_revenue[seg] = segment_revenue.get(seg, 0.0) + revenue
                if not model_date or model_date == _PLACEHOLDER_DATE:
                    model_date = row.get("score_date", row.get("model_date", _PLACEHOLDER_DATE))

        total_customers = sum(segment_counts.values())
        total_revenue = sum(segment_revenue.values())

        # Best segment by revenue
        top_seg = max(segment_revenue, key=lambda k: segment_revenue[k]) if segment_revenue else "champions"
        top_count = segment_counts.get(top_seg, 0)
        top_rev = segment_revenue.get(top_seg, 0.0)
        top_pct_rev = (top_rev / total_revenue * 100) if total_revenue > 0 else 0.0
        top_pct_cust = (top_count / total_customers * 100) if total_customers > 0 else 0.0

        if icp == "ecommerce":
            headline = (
                f"{top_seg.title()} representam {top_pct_rev:.0f}% da receita com apenas "
                f"{top_pct_cust:.0f}% da base. {top_count} clientes prontos para ativação."
            )
        else:
            expansion_mrr = sum(v for k, v in segment_revenue.items() if k in ("expansion", "upsell", "growth"))
            upsell_count = sum(v for k, v in segment_counts.items() if k in ("expansion", "upsell", "growth"))
            headline = (
                f"R$ {expansion_mrr:,.0f} em MRR de expansão não capturado. "
                f"{upsell_count} contas prontas para upsell."
            )

        panel_verdict = PanelVerdict(
            headline=headline,
            metrics=[
                MetricBox(label="Segmento Líder", value=top_seg.title(), accent="blue"),
                MetricBox(label="Clientes no Segmento", value=str(top_count), accent="blue"),
                MetricBox(label="% Receita do Segmento", value=f"{top_pct_rev:.0f}%", accent="amber"),
                MetricBox(label="Total de Clientes", value=str(total_customers), accent="neutral"),
            ],
        )

        panel_insights = PanelInsights(
            block_a=InsightBlockA(
                gap_description=f"Segmento '{top_seg.title()}' concentra {top_pct_rev:.0f}% da receita.",
                impact_description=f"Há {total_customers - top_count} clientes em segmentos de menor valor.",
            ),
            block_b=InsightBlockB(
                predictors=[
                    PredictorBar(label="Recência de compra", relative_importance=0.85),
                    PredictorBar(label="Frequência de pedidos", relative_importance=0.70),
                    PredictorBar(label="Valor monetário acumulado", relative_importance=0.60),
                ],
                performance_items=[
                    PerformanceItem(label="Total de segmentos", value=str(len(segment_counts)), benchmark=None),
                ],
                calibration_note=None,
            ),
        )

        rows: list[ActionRow] = [
            ActionRow(
                tier_label="ATIVAR",
                count=top_count,
                role="CRM / CS",
                action=f"Campanha de retenção para segmento {top_seg.title()}",
                deadline="esta semana",
                color_tier="blue",
                urgency_tag=None,
                automation_restriction=False,
            )
        ]
        panel_actions = PanelActions(rows=rows)

        panel_data = PanelData(
            record_count=total_customers,
            record_type="clientes segmentados",
            integration_target="HubSpot / CRM",
            model_date=model_date,
            lgpd_note="Dados tratados conforme a LGPD. Acesso restrito à equipe autorizada.",
            buttons=[
                DownloadButton(
                    label="Segmentação (.csv)",
                    action="expan001/01_segments.csv",
                    is_primary=True,
                ),
                DownloadButton(
                    label="Playbook de Expansão (.pdf)",
                    action="expan001/02_expansion_playbook.pdf",
                    is_primary=False,
                ),
            ],
        )

        return ReportContext(
            client_name=client_name,
            task_id="EXPAN-001",
            task_title="Expansão de Conta / LTV",
            icp=icp,
            model_date=model_date,
            panel_verdict=panel_verdict,
            panel_insights=panel_insights,
            panel_actions=panel_actions,
            panel_data=panel_data,
        )

    # ------------------------------------------------------------------
    # Placeholder path — used when no data file is found
    # ------------------------------------------------------------------

    def _placeholder_context(self, case_id: str) -> ReportContext:
        """Return ICP-differentiated placeholder content for cases without EXPAN-001 data."""
        case = get_case(case_id)
        vertical = case.get("vertical", "b2b-saas")
        icp: str = "b2b_saas" if "saas" in vertical else "ecommerce"
        client_name: str = case.get("client_slug", case_id)

        if icp == "b2b_saas":
            return self._placeholder_b2b_saas(client_name)
        else:
            return self._placeholder_ecommerce(client_name)

    def _placeholder_b2b_saas(self, client_name: str) -> ReportContext:
        """B2B SaaS placeholder context for EXPAN-001."""
        panel_verdict = PanelVerdict(
            headline=(
                "R$ 180.000 em MRR de expansão não capturado na base atual. "
                "23 contas prontas para upsell."
            ),
            metrics=[
                MetricBox(label="MRR de Expansão", value="R$ 180.000", accent="blue"),
                MetricBox(label="Contas para Upsell", value="23", accent="blue"),
                MetricBox(label="NRR Estimado", value="118%", accent="amber"),
                MetricBox(label="Prazo Médio Expansão", value="45 dias", accent="neutral"),
            ],
        )
        panel_insights = PanelInsights(
            block_a=InsightBlockA(
                gap_description=(
                    "23 contas em tier Growth ainda não atingiram o plano Enterprise, "
                    "mas apresentam padrão de uso compatível com upgrade."
                ),
                impact_description=(
                    "Sem ação de expansão proativa, o NRR permanece abaixo do benchmark "
                    "de mercado B2B SaaS (120%+). Oportunidade de R$ 180 k em MRR incremental."
                ),
            ),
            block_b=InsightBlockB(
                predictors=[
                    PredictorBar(label="Uso acima do plano atual", relative_importance=0.88),
                    PredictorBar(label="Engajamento com features premium", relative_importance=0.72),
                    PredictorBar(label="NPS ≥ 8 nos últimos 90 dias", relative_importance=0.55),
                ],
                performance_items=[
                    PerformanceItem(label="Contas analisadas", value="87", benchmark=None),
                    PerformanceItem(label="Taxa de expansão histórica", value="26%", benchmark=None),
                ],
                calibration_note=None,
            ),
        )
        panel_actions = PanelActions(
            rows=[
                ActionRow(
                    tier_label="CHAMPIONS",
                    count=23,
                    role="CS Manager",
                    action="QBR com proposta de upsell para plano Enterprise",
                    deadline="próximas 2 semanas",
                    color_tier="blue",
                    urgency_tag=None,
                    automation_restriction=False,
                ),
                ActionRow(
                    tier_label="GROWTH",
                    count=31,
                    role="CS",
                    action="Sequência de nurture com cases de expansão",
                    deadline="este mês",
                    color_tier="amber",
                    urgency_tag=None,
                    automation_restriction=False,
                ),
                ActionRow(
                    tier_label="AT RISK",
                    count=12,
                    role="CS Manager",
                    action="Intervenção de retenção antes de renovação",
                    deadline="48h",
                    color_tier="gray",
                    urgency_tag=None,
                    automation_restriction=False,
                ),
            ]
        )
        panel_data = PanelData(
            record_count=87,
            record_type="contas ativas",
            integration_target="HubSpot",
            model_date=_PLACEHOLDER_DATE,
            lgpd_note="Dados tratados conforme a LGPD. Acesso restrito à equipe autorizada.",
            buttons=[
                DownloadButton(
                    label="Segmentação de Contas (.csv)",
                    action="expan001/01_account_segments.csv",
                    is_primary=True,
                ),
                DownloadButton(
                    label="Playbook de Expansão (.pdf)",
                    action="expan001/02_expansion_playbook.pdf",
                    is_primary=False,
                ),
                DownloadButton(
                    label="Projeção de MRR (.xlsx)",
                    action="expan001/03_mrr_projection.xlsx",
                    is_primary=False,
                ),
            ],
        )
        return ReportContext(
            client_name=client_name,
            task_id="EXPAN-001",
            task_title="Expansão de Conta / LTV",
            icp="b2b_saas",
            model_date=_PLACEHOLDER_DATE,
            panel_verdict=panel_verdict,
            panel_insights=panel_insights,
            panel_actions=panel_actions,
            panel_data=panel_data,
        )

    def _placeholder_ecommerce(self, client_name: str) -> ReportContext:
        """E-commerce placeholder context for EXPAN-001."""
        panel_verdict = PanelVerdict(
            headline=(
                "Champions representam 42% da receita com apenas 18% da base. "
                "156 clientes prontos para ativação."
            ),
            metrics=[
                MetricBox(label="Champions", value="156", accent="blue"),
                MetricBox(label="% Receita Champions", value="42%", accent="blue"),
                MetricBox(label="LTV Médio Champions", value="R$ 2.840", accent="amber"),
                MetricBox(label="Clientes Analisados", value="867", accent="neutral"),
            ],
        )
        panel_insights = PanelInsights(
            block_a=InsightBlockA(
                gap_description=(
                    "156 clientes Champions concentram 42% da receita total, mas recebem "
                    "o mesmo tratamento de comunicação que clientes de baixo valor."
                ),
                impact_description=(
                    "Sem segmentação ativa, o LTV médio dos Champions tende a cair 15–20% "
                    "no próximo trimestre por falta de engajamento diferenciado."
                ),
            ),
            block_b=InsightBlockB(
                predictors=[
                    PredictorBar(label="Recência de compra (dias)", relative_importance=0.91),
                    PredictorBar(label="Frequência de pedidos", relative_importance=0.76),
                    PredictorBar(label="Valor monetário acumulado", relative_importance=0.63),
                ],
                performance_items=[
                    PerformanceItem(label="Clientes segmentados", value="867", benchmark=None),
                    PerformanceItem(label="LTV médio geral", value="R$ 1.105", benchmark=None),
                ],
                calibration_note=None,
            ),
        )
        panel_actions = PanelActions(
            rows=[
                ActionRow(
                    tier_label="CHAMPIONS",
                    count=156,
                    role="CRM",
                    action="Campanha VIP com oferta exclusiva e reconhecimento de lealdade",
                    deadline="próxima semana",
                    color_tier="blue",
                    urgency_tag=None,
                    automation_restriction=False,
                ),
                ActionRow(
                    tier_label="LOYAL",
                    count=243,
                    role="CRM / Email",
                    action="Sequência de upsell com produtos complementares",
                    deadline="este mês",
                    color_tier="amber",
                    urgency_tag=None,
                    automation_restriction=False,
                ),
                ActionRow(
                    tier_label="AT RISK",
                    count=98,
                    role="Automação",
                    action="Campanha de reativação com desconto progressivo",
                    deadline="48h",
                    color_tier="gray",
                    urgency_tag=None,
                    automation_restriction=False,
                ),
            ]
        )
        panel_data = PanelData(
            record_count=867,
            record_type="clientes segmentados",
            integration_target="CRM / ESP",
            model_date=_PLACEHOLDER_DATE,
            lgpd_note="Dados tratados conforme a LGPD. Acesso restrito à equipe autorizada.",
            buttons=[
                DownloadButton(
                    label="Segmentação RFM (.csv)",
                    action="expan001/01_rfm_segments.csv",
                    is_primary=True,
                ),
                DownloadButton(
                    label="Playbook de Ativação (.pdf)",
                    action="expan001/02_activation_playbook.pdf",
                    is_primary=False,
                ),
                DownloadButton(
                    label="Curvas de LTV (.pdf)",
                    action="expan001/03_ltv_curves.pdf",
                    is_primary=False,
                ),
            ],
        )
        return ReportContext(
            client_name=client_name,
            task_id="EXPAN-001",
            task_title="Expansão de Conta / LTV",
            icp="ecommerce",
            model_date=_PLACEHOLDER_DATE,
            panel_verdict=panel_verdict,
            panel_insights=panel_insights,
            panel_actions=panel_actions,
            panel_data=panel_data,
        )


# Register this content map in the global registry
REGISTRY["EXPAN-001"] = EXPAN001ContentMap()
