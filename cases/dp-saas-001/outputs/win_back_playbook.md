# Win-Back Playbook — dp-saas-001 / RETEN-001

**Gerado em:** 2026-05-28
**Modelo:** reten-001-saas-v1
**Score date:** 2026-05-28

---

## Visão Geral

Análise de 280 clientes ativos. Segmento crítico: 21.8% da base. Modelo: reten-001-saas-v1.

Distribuição de risco da base:

| Segmento | % da base | % da receita em risco |
|----------|-----------|----------------------|
| Critical | 21.8% | — |
| High     | 0.0%     | —     |
| Medium   | 0.0%   | —   |
| Low      | 78.2%      | —      |

---

## Segmento: CRITICAL (churn_score ≥ 0.80)

**Perfil:** Clientes com alto LTV, baixa recência e engajamento declinante

| Dimensão | Recomendação |
|----------|-------------|
| Timing | Contato imediato — dentro de 48h |
| Canal | WhatsApp + ligação do CS |
| Mensagem | Sentimos sua falta — oferta exclusiva para você voltar |
| Oferta | Desconto de 25% + frete grátis na próxima compra |

---

## Segmento: HIGH (churn_score 0.60–0.79)

**Perfil:** Clientes com recência > 60 dias e queda em frequência

| Dimensão | Recomendação |
|----------|-------------|
| Timing | Contato em 7 dias |
| Canal | Email personalizado + retargeting |
| Mensagem | Desconto especial para reativação |
| Oferta | Desconto de 15% na próxima compra |

---

## Segmento: MEDIUM (churn_score 0.40–0.59)

**Perfil:** Clientes com sinais fracos de desengajamento

| Dimensão | Recomendação |
|----------|-------------|
| Timing | Próxima campanha de reativação |
| Canal | Email automation |
| Mensagem | Novidades e benefícios do programa de fidelidade |
| Oferta | Pontos dobrados na próxima compra |

---

## Métricas de Sucesso

| Métrica | Meta sugerida |
|---------|--------------|
| Taxa de reativação (critical) | ≥ 15% em 30 dias |
| Taxa de reativação (high) | ≥ 25% em 60 dias |
| Receita recuperada estimada | a calcular com dados reais de GMV |
