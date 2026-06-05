"""ICP-specific configuration for AQUIS-002 deliverables."""

from __future__ import annotations

from pathlib import Path

from .aquis002_models import IcpConfig

_TEMPLATES_DIR = Path(__file__).parent.parent.parent / "templates"

_ECOMMERCE_EXCEPTION_91 = (
    "**Protocolo 9.1 — Cobertura de UTM Insuficiente**: Mais de 30% dos primeiros pedidos "
    "nao possuem UTM identificado. A analise foi realizada com base no subconjunto rastreado "
    "(cobertura declarada). Os resultados devem ser interpretados com cautela: o canal real "
    "de origem de parte da base e desconhecido. Recomenda-se configurar UTM completo na "
    "plataforma antes de executar AQUIS-002 novamente para resultados com cobertura total."
)

_ECOMMERCE_EXCEPTION_92 = (
    "**Protocolo 9.2 — LTV < CAC em Todos os Canais**: O LTV calculado em 12 meses e "
    "inferior ao CAC em todos os canais analisados. Isso e indicativo de um problema "
    "sistemico de retencao -- nao de aquisicao. **Recomendacao: priorizar RETEN-001 "
    "(Churn / Win-back Prediction) antes de qualquer realocacao de budget entre canais.** "
    "Uma realocacao de budget sem resolver o problema de retencao nao melhorara o LTV:CAC."
)

_ECOMMERCE_BENCHMARK_BOX = """
**Benchmarks de Referencia -- E-commerce Brasileiro**

| Metrica | Benchmark Saudavel |
|---|---|
| Retencao M3 | 40--60% |
| Retencao M12 | 20--35% |
| LTV:CAC (12 meses) | >= 3:1 |
| Payback period (canais pagos) | 4--8 meses |
| Taxa de recompra 90 dias | 30--50% |

Se o cliente estiver abaixo dos benchmarks: o problema esta no produto/retencao, nao na midia.
Se estiver acima: o gargalo provavelmente esta na aquisicao -- escalar o que funciona.
"""

_SAAS_EXCEPTION_91 = (
    "**Protocolo 9.1 — Canal de Origem Ausente**: Mais de 30% das contas nao possuem "
    "canal de origem identificado no CRM. A analise foi realizada com base no subconjunto "
    "rastreado. Os resultados devem ser interpretados com cautela: o canal real de parte "
    "da base e desconhecido. Recomenda-se configurar lead_source no CRM com cobertura >= 70% "
    "antes de executar AQUIS-002 novamente."
)

_SAAS_EXCEPTION_92 = (
    "**Protocolo 9.2 — NRR < 100% em Todos os Canais**: O Net Revenue Retention calculado "
    "em 12 meses e inferior a 100% em todos os canais analisados. Isso e indicativo de um "
    "problema sistemico de retencao e expansao -- nao de aquisicao. **Recomendacao: "
    "priorizar RETEN-001 (Churn Prediction) antes de qualquer realocacao de budget.** "
    "Um NRR < 100% significa que a base existente esta encolhendo; escalar aquisicao "
    "nesse cenario apenas amplia o problema."
)

_SAAS_BENCHMARK_BOX = """
**Benchmarks de Referencia -- B2B SaaS (ARR R$2M--20M, Brasil)**

| Metrica | Benchmark Saudavel |
|---|---|
| GRR (Gross Revenue Retention) | >= 85% |
| NRR (Net Revenue Retention) | >= 100% (excelente: >= 110%) |
| LTV:CAC (12 meses) | >= 3:1 |
| Payback period (canais pagos) | 12--18 meses |
| Churn mensal medio | 1,5--3% (alerta: > 4%) |

Se NRR < 100%: o problema esta na retencao e expansao, nao na aquisicao.
Priorizar RETEN-001 antes de AQUIS-002.
"""

_CONFIGS: dict[str, IcpConfig] = {
    "ecommerce": IcpConfig(
        vertical="ecommerce",
        icp_label="E-commerce com Recorrencia",
        cohort_metric_label="Receita Acumulada (R$)",
        matrix_y_axis_label="LTV 12 meses (R$)",
        ltv_cac_healthy_ratio=3.0,
        retention_m3_range=(0.40, 0.60),
        retention_m12_range=(0.20, 0.35),
        payback_typical_months=(4, 8),
        nrr_healthy=None,
        nrr_excellent=None,
        churn_monthly_alert=None,
        exception_91_text=_ECOMMERCE_EXCEPTION_91,
        exception_92_text=_ECOMMERCE_EXCEPTION_92,
        benchmark_box_text=_ECOMMERCE_BENCHMARK_BOX,
        report_template_path=_TEMPLATES_DIR / "aquis002_report_ecomm_template.md",
    ),
    "b2b-saas": IcpConfig(
        vertical="b2b-saas",
        icp_label="B2B SaaS (ARR R$2M--20M)",
        cohort_metric_label="MRR Retention (%)",
        matrix_y_axis_label="NRR 12 meses (%)",
        ltv_cac_healthy_ratio=3.0,
        retention_m3_range=(0.85, 1.00),
        retention_m12_range=(0.80, 0.95),
        payback_typical_months=(12, 18),
        nrr_healthy=1.00,
        nrr_excellent=1.10,
        churn_monthly_alert=0.04,
        exception_91_text=_SAAS_EXCEPTION_91,
        exception_92_text=_SAAS_EXCEPTION_92,
        benchmark_box_text=_SAAS_BENCHMARK_BOX,
        report_template_path=_TEMPLATES_DIR / "aquis002_report_saas_template.md",
    ),
}


def get_config(vertical: str) -> IcpConfig:
    """Return the IcpConfig for the given vertical.

    Accepts both specific variants (e.g., 'ecommerce-pet') and canonical keys
    ('ecommerce', 'b2b-saas').
    """
    if vertical in _CONFIGS:
        return _CONFIGS[vertical]
    # Map DIAG-001-style verticals
    if vertical.startswith("ecommerce"):
        return _CONFIGS["ecommerce"]
    raise ValueError(
        f"Unknown vertical '{vertical}'. Valid values: {list(_CONFIGS.keys())}"
    )
