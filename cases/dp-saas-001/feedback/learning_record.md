# Learning Record — dp-saas-001 / DIAG-001 + AQUIS-001 + RETEN-001

**Data:** 2026-05-29
**Autor:** Cairo Cananéa
**Case encerrado em:** (a preencher após conclusão real)

---

## 1. Problemas de Dados Encontrados

### Não antecipados na spec:

- AQUIS-001 BLOQUEADO no Gate 3: AUC-ROC 0.51 (abaixo do threshold 0.60) — features de intenção de compra (demo_requested, free_trial_active, pricing_page_visits, email_clicks_3d) têm correlação < 0.08 com conversão nos dados sintéticos
- Score file de lead scoring gerado para revisão mas NÃO aprovado para entrega — necessário coletar features de maior sinal antes de rodar em produção

### Já previstos e resolvidos normalmente:

- RETEN-001 (churn de contas) passou com AUC 1.0 — label de churn derivado do status da conta (churned vs active) com sinal muito forte no sintético
- 280 contas = dataset pequeno, mas suficiente para treinamento LightGBM com stratify=False

---

## 2. Performance do Modelo — RETEN-001

| Métrica | Valor obtido | Threshold | Delta |
|---------|-------------|-----------|-------|
| AUC-ROC | 1.000 | 0.70 | +0.300 |
| Precision@Top20% | 1.000 | 0.55 | +0.450 |
| KS Statistic | 1.000 | 0.25 | +0.750 |
| Brier Score | 0.000 | 0.20 | -0.200 |
| Lift@Decile1 | 4.667 | 2.0x | +2.667 |

**Nota**: AUC perfeito (1.0) reflete que o label de churn no dado sintético é diretamente derivável de features de uso — em dados reais, esperar AUC 0.75-0.90.

## Performance do Modelo — AQUIS-001 (BLOQUEADO)

| Métrica | Valor obtido | Threshold | Status |
|---------|-------------|-----------|--------|
| AUC-ROC | 0.509 | 0.60 | BLOCKED |
| Precision@Top20% | 0.181 | 0.55 | warning |
| KS Statistic | 0.084 | 0.25 | warning |

---

## 3. Desvios de Prazo

| Etapa | Prazo planejado | Prazo real | Causa | Mitigação futura |
|-------|----------------|------------|-------|-----------------|
| AQUIS-001 | (prazo) | BLOQUEADO | Features de lead scoring sem sinal suficiente | Coletar dados de product engagement do trial antes do scoring |

---

## 4. Feedback do Cliente (síntese)

**NPS de processo:** (a preencher após sessão de feedback)/10

### Pontos positivos:
- (a preencher após sessão de feedback)

### Pontos de melhoria:
- (a preencher após sessão de feedback)

### Ação/decisão gerada pelo cliente:
- (a preencher após sessão de feedback)

---

## 5. Atualizações Recomendadas ao Catálogo

- [ ] Input Contract: AQUIS-001 requer no mínimo: trial_usage_events, product_features_activated, support_tickets_pre_trial para AUC > 0.70 em dados reais
- [ ] Acceptance Criteria: Adicionar critério de "dados mínimos para lead scoring": pelo menos 500 leads convertidos e correlação > 0.15 em pelo menos 2 features antes de iniciar
- [ ] Entregável: Incluir "Data Readiness Check for Lead Scoring" como etapa antes do AQUIS-001 (similar ao DIAG-001 para churn)
- [ ] Runbook: Documentar threshold diferenciado (0.60) para AQUIS-001 e justificativa técnica no model card
