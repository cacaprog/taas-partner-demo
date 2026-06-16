"""ICP dispatch for AQUIS-001 deliverables — saas | ecommerce."""

from __future__ import annotations

from pathlib import Path

from shared.generators.builders.aquis001_models import VerticalConfig

_TEMPLATES_DIR = Path(__file__).parents[2] / "templates"

# ── SaaS ─────────────────────────────────────────────────────────────────────

_SAAS_FEATURE_LABELS: dict[str, str] = {
    "demo_requested":        "Demo solicitada",
    "pricing_visits_high":   "Visitou pagina de precos >=3x nos ultimos 7 dias",
    "email_clicks_high":     "Alta taxa de clique em e-mails (>=2 cliques em 3 dias)",
    "company_size_fit":      "Porte da empresa dentro do ICP (51-500 funcionarios)",
    "free_trial_active":     "Trial ativo no momento da analise",
    "engagement_score":      "Score de engajamento composto (multiplos sinais)",
    "lead_source_enc":       "Canal de origem do lead",
    "company_size_enc":      "Faixa de tamanho da empresa",
}

_SAAS_FEATURE_CATEGORIES: dict[str, str] = {
    "demo_requested":        "sinais de urgencia",
    "pricing_visits_high":   "comportamento digital",
    "email_clicks_high":     "comportamento digital",
    "company_size_fit":      "firmografico",
    "free_trial_active":     "sinais de urgencia",
    "engagement_score":      "comportamento digital",
    "lead_source_enc":       "firmografico",
    "company_size_enc":      "firmografico",
}

_SAAS_APPROACH_OVERRIDES: dict = {
    ("hot", "demo_requested"):      "Contato imediato -- lead solicitou demo, prioridade AE para agendar call",
    ("hot", "free_trial_active"):   "Contato imediato -- trial ativo, janela de conversao aberta agora",
    ("warm", "pricing_visits_high"): "SDR: mencionar planos e ROI -- lead pesquisou precos recentemente",
}

_SAAS_APPROACH_DEFAULTS: dict[str, str] = {
    "hot":      "Contato em ate 2h -- multiplos sinais de intencao detectados",
    "warm":     "Qualificacao SDR + nurture estruturado em 24h",
    "nurture":  "Sequencia automatizada de conteudo -- sem custo de SDR por agora",
    "suppress": "Fora do ICP -- nao alocar tempo de SDR",
}

# ── E-commerce ────────────────────────────────────────────────────────────────

_ECOMM_FEATURE_LABELS: dict[str, str] = {
    "trial_completed":           "Trial/degustacao concluido",
    "visited_subscription_page": "Visitou pagina do clube de assinatura",
    "referral_source":           "Lead indicado por assinante existente",
    "coupon_code_used":          "Usou cupom de desconto no cadastro",
    "email_opens_before_conv":   "Alto engajamento por e-mail antes da conversao",
    "days_since_signup":         "Tempo na base sem converter (risco de esfriamento)",
    "n_products_viewed":         "Numero de produtos visualizados antes do cadastro",
    "device_type":               "Dispositivo de cadastro (mobile vs. desktop)",
}

_ECOMM_FEATURE_CATEGORIES: dict[str, str] = {
    "trial_completed":           "sinais de urgencia",
    "visited_subscription_page": "comportamento digital",
    "referral_source":           "perfil do contato",
    "coupon_code_used":          "comportamento digital",
    "email_opens_before_conv":   "comportamento digital",
    "days_since_signup":         "firmografico",
    "n_products_viewed":         "comportamento digital",
    "device_type":               "firmografico",
}

_ECOMM_APPROACH_OVERRIDES: dict = {
    ("hot", "trial_completed"):           "Contato imediato -- trial concluido, lead pronto para assinar",
    ("hot", "referral_source"):           "Contato imediato -- indicado por assinante, maior propensao a converter",
    ("warm", "visited_subscription_page"): "ESP: enviar oferta direta do clube -- visitou pagina de assinatura recentemente",
}

_ECOMM_APPROACH_DEFAULTS: dict[str, str] = {
    "hot":      "Contato em ate 2h -- multiplos sinais de intencao detectados",
    "warm":     "ESP: sequencia de nurture do clube em 24h",
    "nurture":  "Fluxo automatizado de conteudo sobre o clube -- sem custo de SDR",
    "suppress": "Fora do perfil -- nao incluir em campanhas ativas do clube",
}


# ── Dispatcher ────────────────────────────────────────────────────────────────

def get_config(icp: str) -> VerticalConfig:
    """Return the VerticalConfig for the given ICP variant."""
    if icp == "saas":
        return VerticalConfig(
            icp="saas",
            report_template_path=_TEMPLATES_DIR / "aquis001_report_saas_template.md",
            icp_score_columns=["company_size", "vertical", "contact_title"],
            auc_threshold=0.72,
            precision_threshold=0.60,
            integration_context="SDR/AE workflow",
            feature_labels=_SAAS_FEATURE_LABELS,
            feature_categories=_SAAS_FEATURE_CATEGORIES,
            approach_overrides=_SAAS_APPROACH_OVERRIDES,
            approach_defaults=_SAAS_APPROACH_DEFAULTS,
            avg_deal_value_brl=18_000.0,
            conversion_delta=0.15,
        )
    if icp == "ecommerce":
        return VerticalConfig(
            icp="ecommerce",
            report_template_path=_TEMPLATES_DIR / "aquis001_report_ecomm_template.md",
            icp_score_columns=["referral_flag", "trial_completed", "days_in_base"],
            auc_threshold=0.70,
            precision_threshold=0.60,
            integration_context="ESP/CRM workflow",
            feature_labels=_ECOMM_FEATURE_LABELS,
            feature_categories=_ECOMM_FEATURE_CATEGORIES,
            approach_overrides=_ECOMM_APPROACH_OVERRIDES,
            approach_defaults=_ECOMM_APPROACH_DEFAULTS,
            avg_deal_value_brl=720.0,
            conversion_delta=0.12,
        )
    raise ValueError(f"Unknown ICP variant: {icp!r}. Valid values: 'saas', 'ecommerce'")
