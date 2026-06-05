"""Content map for DIAG-001b (Diagnóstico de Funil) — Universal Output Template.

Placeholder implementation — no DIAG-001b data files exist in demo cases yet.
Produces ICP-differentiated placeholder content.
"""

from __future__ import annotations

from shared.generators.builders.content_maps import REGISTRY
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

_PLACEHOLDER_DATE = "2026-06-02"


class DIAG001bContentMap:
    """Content map for DIAG-001b: Diagnóstico de Funil."""

    task_id = "DIAG-001b"
    supported_icps = ["b2b_saas", "ecommerce"]

    def build(self, case_id: str) -> ReportContext:
        case = get_case(case_id)
        vertical = case.get("vertical", "b2b-saas")
        icp: str = "b2b_saas" if "saas" in vertical else "ecommerce"
        client_name: str = case.get("client_slug", case_id)

        if icp == "b2b_saas":
            return self._placeholder_b2b_saas(client_name)
        return self._placeholder_ecommerce(client_name)

    def _placeholder_b2b_saas(self, client_name: str) -> ReportContext:
        return ReportContext(
            client_name=client_name,
            task_id="DIAG-001b",
            task_title="Diagnóstico de Funil",
            icp="b2b_saas",
            model_date=_PLACEHOLDER_DATE,
            panel_verdict=PanelVerdict(
                headline=(
                    "A etapa de demo → proposta perde 68% dos leads qualificados. "
                    "R$ 94.000 em MRR potencial bloqueado por gap de conversão."
                ),
                metrics=[
                    MetricBox(label="Etapa com Maior Gap", value="Demo → Proposta", accent="blue"),
                    MetricBox(label="MRR Impactado", value="R$ 94.000", accent="amber"),
                    MetricBox(label="Taxa no Gap vs. Benchmark", value="12% vs 32%", accent="amber"),
                    MetricBox(label="Hipóteses Levantadas", value="4", accent="neutral"),
                ],
            ),
            panel_insights=PanelInsights(
                block_a=InsightBlockA(
                    gap_description=(
                        "A etapa demo → proposta converte apenas 12% — 20pp abaixo do benchmark "
                        "de mercado B2B SaaS (32%)."
                    ),
                    impact_description=(
                        "Se a taxa subir para o benchmark, o pipeline acrescenta R$ 94.000 "
                        "em MRR potencial nos próximos 90 dias."
                    ),
                ),
                block_b=InsightBlockB(
                    predictors=[
                        PredictorBar(label="Tempo médio demo → proposta (dias)", relative_importance=0.85),
                        PredictorBar(label="Taxa de no-show em demo", relative_importance=0.67),
                        PredictorBar(label="Qualidade MQL (score ≥ 70)", relative_importance=0.52),
                    ],
                    performance_items=[
                        PerformanceItem(
                            label="Taxa atual demo → proposta",
                            value="12%",
                            benchmark="Benchmark: 32%",
                        ),
                    ],
                    calibration_note=None,
                ),
            ),
            panel_actions=PanelActions(
                rows=[
                    ActionRow(
                        tier_label="PRIORIDADE",
                        count=None,
                        role="Head de Vendas",
                        action="Revisar processo de follow-up pós-demo com script estruturado",
                        deadline="próximas 2 semanas",
                        color_tier="blue",
                        urgency_tag=None,
                        automation_restriction=False,
                    ),
                    ActionRow(
                        tier_label="MONITORAR",
                        count=None,
                        role="RevOps",
                        action="Medir taxa de conversão semanalmente até atingir benchmark",
                        deadline="90 dias",
                        color_tier="amber",
                        urgency_tag=None,
                        automation_restriction=False,
                    ),
                ]
            ),
            panel_data=PanelData(
                record_count=0,
                record_type="oportunidades analisadas",
                integration_target="HubSpot",
                model_date=_PLACEHOLDER_DATE,
                lgpd_note="Dados tratados conforme a LGPD. Acesso restrito à equipe autorizada.",
                buttons=[
                    DownloadButton(label="Mapa de Funil (.pdf)", action="diag001b/funnel_map.pdf", is_primary=True),
                    DownloadButton(label="Análise de Gaps (.xlsx)", action="diag001b/gap_analysis.xlsx", is_primary=False),
                ],
            ),
        )

    def _placeholder_ecommerce(self, client_name: str) -> ReportContext:
        return ReportContext(
            client_name=client_name,
            task_id="DIAG-001b",
            task_title="Diagnóstico de Funil",
            icp="ecommerce",
            model_date=_PLACEHOLDER_DATE,
            panel_verdict=PanelVerdict(
                headline=(
                    "O checkout perde 74% dos visitantes que adicionam ao carrinho. "
                    "R$ 218.000 em receita não capturada por mês."
                ),
                metrics=[
                    MetricBox(label="Etapa com Maior Gap", value="Carrinho → Checkout", accent="blue"),
                    MetricBox(label="Receita Não Capturada", value="R$ 218.000/mês", accent="amber"),
                    MetricBox(label="Taxa no Gap vs. Benchmark", value="26% vs 55%", accent="amber"),
                    MetricBox(label="Hipóteses Levantadas", value="5", accent="neutral"),
                ],
            ),
            panel_insights=PanelInsights(
                block_a=InsightBlockA(
                    gap_description=(
                        "O funil de checkout converte apenas 26% dos carrinhos — "
                        "29pp abaixo do benchmark e-commerce (55%)."
                    ),
                    impact_description=(
                        "Com conversão no benchmark, a receita mensal cresceria "
                        "R$ 218.000 sem aumento de tráfego."
                    ),
                ),
                block_b=InsightBlockB(
                    predictors=[
                        PredictorBar(label="Abandono na etapa de frete", relative_importance=0.88),
                        PredictorBar(label="Formulário de endereço extenso", relative_importance=0.71),
                        PredictorBar(label="Ausência de checkout como convidado", relative_importance=0.55),
                    ],
                    performance_items=[
                        PerformanceItem(
                            label="Taxa carrinho → checkout",
                            value="26%",
                            benchmark="Benchmark: 55%",
                        ),
                    ],
                    calibration_note=None,
                ),
            ),
            panel_actions=PanelActions(
                rows=[
                    ActionRow(
                        tier_label="PRIORIDADE",
                        count=None,
                        role="Produto / UX",
                        action="Simplificar checkout: frete na tela do carrinho + guest checkout",
                        deadline="próximas 3 semanas",
                        color_tier="blue",
                        urgency_tag=None,
                        automation_restriction=False,
                    ),
                    ActionRow(
                        tier_label="MONITORAR",
                        count=None,
                        role="Analytics",
                        action="Medir taxa de conversão por etapa semanalmente",
                        deadline="60 dias",
                        color_tier="amber",
                        urgency_tag=None,
                        automation_restriction=False,
                    ),
                ]
            ),
            panel_data=PanelData(
                record_count=0,
                record_type="sessões analisadas",
                integration_target="Google Analytics / VTEX",
                model_date=_PLACEHOLDER_DATE,
                lgpd_note="Dados tratados conforme a LGPD. Acesso restrito à equipe autorizada.",
                buttons=[
                    DownloadButton(label="Mapa de Funil (.pdf)", action="diag001b/funnel_map.pdf", is_primary=True),
                    DownloadButton(label="Análise de Gaps (.xlsx)", action="diag001b/gap_analysis.xlsx", is_primary=False),
                ],
            ),
        )


REGISTRY["DIAG-001b"] = DIAG001bContentMap()
