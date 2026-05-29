# Win-Back Playbook — {CASE_ID} / RETEN-001

**Gerado em:** {DATE}
**Modelo:** {MODEL_VERSION}
**Score date:** {SCORE_DATE}

---

## Visão Geral

{OVERVIEW}

Distribuição de risco da base:

| Segmento | % da base | % da receita em risco |
|----------|-----------|----------------------|
| Critical | {PCT_CRITICAL} | {REV_CRITICAL} |
| High     | {PCT_HIGH}     | {REV_HIGH}     |
| Medium   | {PCT_MEDIUM}   | {REV_MEDIUM}   |
| Low      | {PCT_LOW}      | {REV_LOW}      |

---

## Segmento: CRITICAL (churn_score ≥ 0.80)

**Perfil:** {CRITICAL_PROFILE}

| Dimensão | Recomendação |
|----------|-------------|
| Timing | Contato imediato — dentro de 48h |
| Canal | {CRITICAL_CHANNEL} |
| Mensagem | {CRITICAL_MESSAGE} |
| Oferta | {CRITICAL_OFFER} |

---

## Segmento: HIGH (churn_score 0.60–0.79)

**Perfil:** {HIGH_PROFILE}

| Dimensão | Recomendação |
|----------|-------------|
| Timing | Contato em 7 dias |
| Canal | {HIGH_CHANNEL} |
| Mensagem | {HIGH_MESSAGE} |
| Oferta | {HIGH_OFFER} |

---

## Segmento: MEDIUM (churn_score 0.40–0.59)

**Perfil:** {MEDIUM_PROFILE}

| Dimensão | Recomendação |
|----------|-------------|
| Timing | Próxima campanha de reativação |
| Canal | {MEDIUM_CHANNEL} |
| Mensagem | {MEDIUM_MESSAGE} |
| Oferta | {MEDIUM_OFFER} |

---

## Métricas de Sucesso

| Métrica | Meta sugerida |
|---------|--------------|
| Taxa de reativação (critical) | ≥ 15% em 30 dias |
| Taxa de reativação (high) | ≥ 25% em 60 dias |
| Receita recuperada estimada | {ESTIMATED_RECOVERY} |
