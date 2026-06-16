"""ICP-specific configuration for DIAG-001 deliverables."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TaskDefinition:
    task_id: str
    task_name: str


@dataclass
class ViabilityRule:
    """A rule that adjusts a task's viability based on a quality metric threshold."""
    task_id: str
    metric: str
    operator: str
    threshold: float
    result_status: str
    blocking_signal: str
    unmet_precondition: str


@dataclass
class VerticalConfig:
    vertical: str
    icp_label: str

    # Healthy data thresholds
    customer_id_fill_min: float
    history_months_min: float
    channel_source_fill_min: float

    # Tasks evaluated in viability matrix
    catalog_tasks: list[TaskDefinition]

    # Viability rules applied automatically
    viability_rules: list[ViabilityRule]

    # ICP-specific risk signals for the report
    risk_signals: list[str]

    # Human-readable labels for ICP-specific fields in the inventory
    icp_specific_fields: list[str]


_ECOMMERCE_TASKS = [
    TaskDefinition("RETEN-001", "Churn / Win-back Prediction"),
    TaskDefinition("AQUIS-002", "Attribution Modeling"),
    TaskDefinition("EXPAN-001", "LTV Prediction"),
    TaskDefinition("CONT-001", "Email Influence Analysis"),
    TaskDefinition("IA-001", "Recommendation Engine"),
]

_ECOMMERCE_RULES = [
    ViabilityRule(
        task_id="RETEN-001",
        metric="customer_id_fill_rate",
        operator="<",
        threshold=0.60,
        result_status="yellow",
        blocking_signal="Taxa de identificação de compradores < 60% — modelagem individual limitada",
        unmet_precondition="customer_id fill rate ≥ 60% (atual < 60%)",
    ),
    ViabilityRule(
        task_id="RETEN-001",
        metric="customer_id_fill_rate",
        operator="<",
        threshold=0.40,
        result_status="red",
        blocking_signal="Guest checkout > 60% — impossibilita modelagem individual",
        unmet_precondition="customer_id fill rate ≥ 60% (atual < 40%)",
    ),
    ViabilityRule(
        task_id="EXPAN-001",
        metric="customer_id_fill_rate",
        operator="<",
        threshold=0.60,
        result_status="yellow",
        blocking_signal="Taxa de identificação de compradores < 60% — LTV limitado à base identificada",
        unmet_precondition="customer_id fill rate ≥ 60% para LTV individual",
    ),
    ViabilityRule(
        task_id="AQUIS-002",
        metric="channel_source_fill_rate",
        operator="<",
        threshold=0.70,
        result_status="red",
        blocking_signal="UTM ausente em > 30% dos pedidos — cobertura insuficiente para Attribution Modeling",
        unmet_precondition="channel_source fill rate ≥ 70% (atual < 70%)",
    ),
    ViabilityRule(
        task_id="EXPAN-001",
        metric="customer_id_fill_rate",
        operator="<",
        threshold=0.30,
        result_status="red",
        blocking_signal="Guest checkout > 70% — impossibilita qualquer modelagem de LTV individual",
        unmet_precondition="customer_id fill rate ≥ 30% para LTV mínimo viável",
    ),
    ViabilityRule(
        task_id="CONT-001",
        metric="history_months",
        operator="<",
        threshold=6.0,
        result_status="red",
        blocking_signal="Histórico < 6 meses — insuficiente para análise de influência de e-mail",
        unmet_precondition="Histórico ESP ≥ 12 meses com eventos por customer_id",
    ),
    ViabilityRule(
        task_id="IA-001",
        metric="history_months",
        operator="<",
        threshold=6.0,
        result_status="red",
        blocking_signal="Histórico < 6 meses — insuficiente para treinamento de recommendation engine",
        unmet_precondition="Histórico de compras ≥ 12 meses com product_id",
    ),
]

_ECOMMERCE_RISK_SIGNALS = [
    "Guest checkout > 40%: impossibilita modelagem de comportamento individual (RETEN-001, EXPAN-001)",
    "Clube em planilha separada sem integração: requer ETL manual para qualquer análise",
    "UTM ausente em > 30% dos pedidos: impossibilita AQUIS-002 com cobertura adequada",
    "Integração VTEX ↔ ESP inativa: impossibilita CONT-001 e IA-001",
]

_ECOMMERCE_ICP_FIELDS = [
    "Taxa de guest checkout (compras sem customer_id cadastrado)",
    "Integração plataforma ↔ ESP (status: ativa / inativa / desatualizada)",
    "Sistema de clube/assinatura (nativo da plataforma / externo / planilha)",
    "Cobertura de UTM nos pedidos (canal de origem gravado no pedido)",
    "GA4 Enhanced E-commerce com User ID configurado",
]

_B2B_SAAS_TASKS = [
    TaskDefinition("RETEN-001", "Churn Prediction"),
    TaskDefinition("AQUIS-001", "Lead Scoring"),
    TaskDefinition("EXPAN-001", "LTV / Account Expansion"),
    TaskDefinition("AQUIS-002", "Attribution Modeling"),
]

_B2B_SAAS_RULES = [
    ViabilityRule(
        task_id="RETEN-001",
        metric="product_usage_available",
        operator="==",
        threshold=0.0,
        result_status="yellow",
        blocking_signal="Dados de uso do produto ausentes — poder preditivo de churn reduzido",
        unmet_precondition="Dados de uso do produto por account_id (mínimo 12 meses)",
    ),
    ViabilityRule(
        task_id="RETEN-001",
        metric="history_months",
        operator="<",
        threshold=12.0,
        result_status="yellow",
        blocking_signal="Histórico de contratos < 12 meses — insuficiente para ciclos completos de renovação",
        unmet_precondition="Histórico de contratos ≥ 12 meses",
    ),
    ViabilityRule(
        task_id="EXPAN-001",
        metric="history_months",
        operator="<",
        threshold=12.0,
        result_status="yellow",
        blocking_signal="Histórico < 12 meses — LTV projection limited",
        unmet_precondition="Histórico de contas ≥ 12 meses para projeção de LTV",
    ),
    ViabilityRule(
        task_id="AQUIS-002",
        metric="channel_source_fill_rate",
        operator="<",
        threshold=0.70,
        result_status="red",
        blocking_signal="UTM ausente no CRM — sem rastreamento de canal ao nível de lead",
        unmet_precondition="UTM capturado ao nível de lead no CRM (lead_source fill ≥ 70%)",
    ),
]

_B2B_SAAS_RISK_SIGNALS = [
    "CRM sem dados de uso do produto integrados: sinal preditivo de churn reduzido (RETEN-001)",
    "MRR no CRM diferente do MRR no sistema financeiro: análise de LTV e cohort imprecisa",
    "Accounts vs. Contacts misturados no CRM: reestruturação necessária antes de qualquer task analítica",
    "Histórico de contratos < 12 meses: RETEN-001 viabilidade 🔴 ou 🟡 com limitações",
]

_B2B_SAAS_ICP_FIELDS = [
    "Separação Account / Contact no CRM (unidade de análise é a conta, não o contato)",
    "MRR sincronizado: CRM vs. sistema financeiro (± 5%)",
    "Dados de uso do produto por account_id (ferramenta: Mixpanel / Amplitude / Intercom / logs próprios)",
    "Histórico de contratos: start_date, plan, mrr, upgrades/downgrades por conta",
    "Health score de cliente (quem calcula, frequência de atualização)",
]

_CONFIGS: dict[str, VerticalConfig] = {
    "ecommerce-pet": VerticalConfig(
        vertical="ecommerce-pet",
        icp_label="E-commerce com Recorrência (Pet)",
        customer_id_fill_min=0.60,
        history_months_min=18.0,
        channel_source_fill_min=0.70,
        catalog_tasks=_ECOMMERCE_TASKS,
        viability_rules=_ECOMMERCE_RULES,
        risk_signals=_ECOMMERCE_RISK_SIGNALS,
        icp_specific_fields=_ECOMMERCE_ICP_FIELDS,
    ),
    "ecommerce-moda": VerticalConfig(
        vertical="ecommerce-moda",
        icp_label="E-commerce com Recorrência (Moda)",
        customer_id_fill_min=0.60,
        history_months_min=18.0,
        channel_source_fill_min=0.70,
        catalog_tasks=_ECOMMERCE_TASKS,
        viability_rules=_ECOMMERCE_RULES,
        risk_signals=_ECOMMERCE_RISK_SIGNALS,
        icp_specific_fields=_ECOMMERCE_ICP_FIELDS,
    ),
    "b2b-saas": VerticalConfig(
        vertical="b2b-saas",
        icp_label="B2B SaaS (ARR R$2M–20M)",
        customer_id_fill_min=0.95,
        history_months_min=12.0,
        channel_source_fill_min=0.70,
        catalog_tasks=_B2B_SAAS_TASKS,
        viability_rules=_B2B_SAAS_RULES,
        risk_signals=_B2B_SAAS_RISK_SIGNALS,
        icp_specific_fields=_B2B_SAAS_ICP_FIELDS,
    ),
}


def get_config(vertical: str) -> VerticalConfig:
    if vertical not in _CONFIGS:
        raise ValueError(
            f"Unknown vertical '{vertical}'. Valid values: {list(_CONFIGS.keys())}"
        )
    return _CONFIGS[vertical]
