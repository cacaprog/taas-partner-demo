from __future__ import annotations
from ..models import ImportGuide

_GUIDES: dict[tuple[str, str], ImportGuide] = {
    ("dp-pet-001", "RETEN-001"): ImportGuide(
        esp_name="Klaviyo",
        steps=[
            "No painel Klaviyo, vá em Lists & Segments → Import Contacts.",
            "Faça upload do arquivo CSV e mapeie a coluna 'churn_score' para a propriedade customizada 'Churn Score'.",
            "Salve a importação e use o segmento 'Churn Score > 0.6' para criar o fluxo de win-back.",
        ],
    ),
    ("dp-moda-001", "RETEN-001"): ImportGuide(
        esp_name="Klaviyo",
        steps=[
            "No painel Klaviyo, vá em Lists & Segments → Import Contacts.",
            "Faça upload do arquivo CSV e mapeie 'churn_score' e 'rfm_segment' para propriedades customizadas.",
            "Crie segmentos dinâmicos por 'risk_segment' (high / critical) para acionar automações de win-back.",
        ],
    ),
    ("dp-moda-001", "EXPAN-001"): ImportGuide(
        esp_name="Klaviyo",
        steps=[
            "No painel Klaviyo, vá em Lists & Segments → Import Contacts.",
            "Faça upload do CSV e mapeie 'rfm_segment' e 'ltv_12m_projected' para propriedades customizadas.",
            "Use os segmentos de alto valor para ativar campanhas de upsell e cross-sell.",
        ],
    ),
    ("dp-saas-001", "AQUIS-001"): ImportGuide(
        esp_name="HubSpot",
        steps=[
            "No HubSpot, vá em Contacts → Import → Import File.",
            "Faça upload do CSV e mapeie 'lead_score' e 'priority_tier' para propriedades de contato customizadas.",
            "Crie uma view de SDR filtrada por 'priority_tier = hot' para priorização diária.",
        ],
    ),
    ("dp-saas-001", "RETEN-001"): ImportGuide(
        esp_name="HubSpot",
        steps=[
            "No HubSpot, vá em Companies → Import → Import File.",
            "Faça upload do CSV e mapeie 'churn_score' e 'risk_segment' para propriedades de empresa.",
            "Configure uma tarefa automática de QBR para companies com 'risk_segment = critical'.",
        ],
    ),
}


def build(case_id: str, task_id: str) -> ImportGuide | None:
    return _GUIDES.get((case_id, task_id))
