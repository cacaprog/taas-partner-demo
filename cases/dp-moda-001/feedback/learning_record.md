# Learning Record — dp-moda-001 / RETEN-001 + EXPAN-001

**Data:** 2026-05-29
**Autor:** Cairo Cananéa
**Case encerrado em:** (a preencher após conclusão real)

---

## 1. Problemas de Dados Encontrados

### Não antecipados na spec:

- 325 clientes com pedidos apenas no período de churn window (sem histórico pré-cutoff) — incluídos no score file com score default 0.05 e rfm_segment "new"

### Já previstos e resolvidos normalmente:

- Sazonalidade detectada nos parâmetros do gerador (multiplicadores por mês) — dados distribuídos uniformemente para teste unitário
- Dados faltantes em channel_source para ~5% dos pedidos — preenchidos com "direct" no standardize step

---

## 2. Performance do Modelo

| Métrica | Valor obtido | Threshold | Delta |
|---------|-------------|-----------|-------|
| AUC-ROC | 0.810 | 0.70 | +0.110 |
| Precision@Top20% | 0.994 | 0.55 | +0.444 |
| KS Statistic | 0.524 | 0.25 | +0.274 |
| Brier Score | 0.167 | 0.20 | -0.033 |
| Lift@Decile1 | 1.474 | 2.0x | -0.526 |

**Observação**: AUC mais baixo (0.81) que Pet (0.963) — base Moda com maior diversidade de categorias e sazonalidade introduz mais variância. Gate 3 PASSED_WITH_WARNINGS correto.

---

## 3. Desvios de Prazo

| Etapa | Prazo planejado | Prazo real | Causa | Mitigação futura |
|-------|----------------|------------|-------|-----------------|
| (nenhum desvio em execução sintética) | — | — | — | — |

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

- [ ] Input Contract: Adicionar campo obrigatório "first_purchase_category" para EXPAN-001 (permite segmentação por categoria de entrada)
- [ ] Acceptance Criteria: Especificar que Lift@Decile1 >= 1.5x é aceitável para bases com churn_rate >= 60%
- [ ] Entregável: EXPAN-001 deve incluir projeção de LTV por categoria de produto, não só agregado
- [ ] Runbook: Documentar tratamento de novos clientes (sem histórico pre-cutoff) na cobertura de score
