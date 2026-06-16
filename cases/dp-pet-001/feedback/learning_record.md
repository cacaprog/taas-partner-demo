# Learning Record — dp-pet-001 / RETEN-001 + AQUIS-002

**Data:** 2026-05-29
**Autor:** Cairo Cananéa
**Case encerrado em:** (a preencher após conclusão real)

---

## 1. Problemas de Dados Encontrados

### Não antecipados na spec:

- Clientes com apenas pedidos no período de churn (últimos 90 dias) não tinham features históricas — pipeline adaptado para incluir score padrão baixo (0.05) para novos clientes

### Já previstos e resolvidos normalmente:

- Taxa de fill do customer_id: 72% (acima do threshold de 60%) — Gate 1 passou com warnings
- GMV negativo: < 1% das linhas detectadas e filtradas no standardize step
- Pedidos duplicados: ~2% detectados e removidos no standardize step

---

## 2. Performance do Modelo

| Métrica | Valor obtido | Threshold | Delta |
|---------|-------------|-----------|-------|
| AUC-ROC | 0.963 | 0.70 | +0.263 |
| Precision@Top20% | 1.000 | 0.55 | +0.450 |
| KS Statistic | 0.857 | 0.25 | +0.607 |
| Brier Score | 0.068 | 0.20 | -0.132 |
| Lift@Decile1 | 1.437 | 2.0x | -0.563 |

**Observação**: Lift@Decile1 abaixo do threshold — base com 70% de churn reduz headroom do lift. Considerar ajustar threshold de lift para bases com churn rate > 50%.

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

- [ ] Input Contract: Adicionar validação de customer_id fill rate por segmento (guest checkout vs cadastrados)
- [ ] Acceptance Criteria: Revisar threshold de Lift@Decile1 para bases com churn rate > 50% (sugestão: 1.5x)
- [ ] Entregável: Incluir seção de "novos clientes" no win_back_playbook (score padrão explicado)
- [ ] Runbook: Documentar o tratamento de clientes sem histórico pre-churn-window no pipeline RETEN-001
