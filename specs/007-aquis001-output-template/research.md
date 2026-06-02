# Research: AQUIS-001 Output Template Pipeline

**Phase**: 0 | **Date**: 2026-06-02 | **Plan**: [plan.md](plan.md)

No NEEDS CLARIFICATION items were identified in the technical context. All design decisions were resolved during the brainstorming session (see `docs/superpowers/specs/2026-06-02-aquis001-output-template-design.md`). This document records the key decisions and their rationale for implementation reference.

---

## Decision 1: SHAP library for per-lead factor explanations

**Decision**: Use the `shap` library (`TreeExplainer` for LightGBM, `LinearExplainer` for LogisticRegression fallback) to compute per-lead SHAP values immediately after model training in `aquis001.py`.

**Rationale**: SHAP values provide mathematically grounded, per-instance explanations — the `top_factor_1/2/3` columns in the score file represent the actual features that drove each lead's score, not generic tier-based text. This is more defensible in a demo context and aligns with the B2B SaaS spec's requirement that the SDR understand "not just that the lead is hot, but why."

**Alternatives considered**:
- Heuristic rules (feature value thresholds → Portuguese labels): simpler, zero new dependency, but explanations would be rule-based rather than model-grounded. Rejected because authenticity matters for demo credibility.
- Permutation importance (global, not per-lead): does not support per-lead explanations. Rejected for same reason.

**Fallback**: If `shap` is unavailable or `shap_values()` fails (e.g., unsupported model type), `aquis001.py` logs a warning and skips the parquet export. `aquis001_deliverables.py` then populates `top_factor_1/2/3` with tier-based generic text (e.g., "Lead classificado como hot — múltiplos sinais de intenção detectados").

---

## Decision 2: Feature label lookup in vertical config

**Decision**: Feature names → Portuguese human-readable labels are defined as a dict in `aquis001_vertical_config.py`, keyed by ICP variant. The enricher calls `config.feature_labels.get(feature_name, feature_name)` to convert raw SHAP column names.

**Rationale**: Centralizing the label map in vertical config keeps it ICP-specific (SaaS feature names differ from E-commerce), prevents hardcoding in builder modules, and makes the labels easy to update without touching enricher logic.

**SaaS feature label examples**:
```python
{
    "demo_requested":        "Demo solicitada",
    "pricing_visits_high":   "Visitou página de preços ≥3x nos últimos 7 dias",
    "email_clicks_high":     "Alta taxa de clique em e-mails (≥2 cliques em 3 dias)",
    "company_size_fit":      "Porte da empresa dentro do ICP (51–500 funcionários)",
    "free_trial_active":     "Trial ativo no momento da análise",
    "engagement_score":      "Score de engajamento composto (múltiplos sinais)",
    "lead_source_enc":       "Canal de origem do lead",
    "company_size_enc":      "Faixa de tamanho da empresa",
}
```

**E-commerce feature label examples**:
```python
{
    "trial_completed":           "Trial/degustação concluído",
    "visited_subscription_page": "Visitou página do clube de assinatura",
    "referral_source":           "Lead indicado por assinante existente",
    "coupon_code_used":          "Usou cupom de desconto no cadastro",
    "email_opens_before_conv":   "Alto engajamento por e-mail antes da conversão",
    "days_since_signup":         "Tempo na base sem converter (risco de esfriamento)",
    "n_products_viewed":         "Número de produtos visualizados antes do cadastro",
    "device_type":               "Dispositivo de cadastro (mobile vs. desktop)",
}
```

---

## Decision 3: `recommended_approach` generation

**Decision**: Derive `recommended_approach` from a two-key lookup: `(action_tier, top_feature_name)`. The enricher checks if `top_factor_1`'s raw feature name is in a small "upgrade" set (features that trigger a more specific approach) and falls back to a tier-only string otherwise.

**Rationale**: Avoids a combinatorial explosion of rules while still producing differentiated, useful SDR guidance for the most important signals (demo_requested, trial_completed).

**SaaS lookup**:
```python
APPROACH_OVERRIDES = {
    ("hot", "demo_requested"):     "Contato imediato — lead solicitou demo, prioridade AE para agendar call",
    ("hot", "free_trial_active"):  "Contato imediato — trial ativo, janela de conversão aberta agora",
    ("warm", "pricing_visits_high"): "SDR: mencionar planos e ROI — lead pesquisou preços recentemente",
}
APPROACH_DEFAULTS = {
    "hot":      "Contato em até 2h — múltiplos sinais de intenção detectados",
    "warm":     "Qualificação SDR + nurture estruturado em 24h",
    "nurture":  "Sequência automatizada de conteúdo — sem custo de SDR por agora",
    "suppress": "Fora do ICP — não alocar tempo de SDR",
}
```

---

## Decision 4: Integration doc scope

**Decision**: Entregável 3 is CRM-tool-agnostic — it documents the score file schema, recommended data views (filter/sort logic), update cadence, and LGPD compliance rules. It does NOT prescribe specific HubSpot/Salesforce/Klaviyo field mapping steps.

**Rationale**: The user clarified that "the CRM tool doesn't matter, what matters is the input information they bring to the system." The integration doc focuses on how to USE the outputs operationally, not on CRM-specific import wizards that would go stale.

**Output target**: 1 page A4 — dense reference sheet suitable for printing and keeping at the SDR's desk.

---

## Decision 5: MRR / revenue impact estimate constants

**Decision**: Demo-safe constants defined in `aquis001_vertical_config.py`:

| ICP | Constant | Default value |
|-----|----------|---------------|
| SaaS | `avg_deal_acv_brl` | R$ 18,000 (median ARR for SMB SaaS at R$2M–20M ARR) |
| SaaS | `conversion_delta` | 0.15 (15% lift from baseline with scoring) |
| E-commerce | `avg_subscription_value_brl` | R$ 120/month × 6 months = R$ 720 LTV proxy |
| E-commerce | `conversion_delta` | 0.12 |

**Rationale**: The MRR/revenue section in the executive report must show a plausible number without using real client data. Constants are labeled as "estimativas baseadas em benchmarks do setor" in the report template — transparent that they are estimates.

---

## Existing Code Reuse

The following patterns are lifted directly from `aquis002_deliverables.py` and adapted:

| AQUIS-002 | AQUIS-001 equivalent |
|---|---|
| `MissingInputDataError` | Same class, imported from `aquis001_models.py` |
| `InsufficientChannelDataError` | Not needed (no channel data) |
| `DeliverableManifest` + `ManifestEntry` | Identical structure |
| `EngagementConfig` | Identical structure |
| `check_pii()` | Same regex patterns; exemption rule differs for `01_score_file.csv` |
| `count_pages()` from `aquis002_pdf_utils.py` | Reused directly — no new PDF utils module needed |

**Key reuse decision**: `aquis001_deliverables.py` imports `count_pages` from `aquis002_pdf_utils` rather than duplicating it. This is the only cross-module dependency between AQUIS-001 and AQUIS-002 builder sets.
