# Case Study: E-commerce de Produtos para Pets

**Uma varejista mid-market do segmento pet descobriu que mais da metade da sua base de
clientes estava silenciosamente a caminho da saída — e que o canal em que menos investia
era o que mais retinha.**

---

> "Sabíamos que perdíamos clientes, mas não sabíamos quem, quando ou por quê. Nossa
> abordagem era mandar o mesmo e-mail para todo mundo e torcer."
> — Head de CRM, e-commerce de produtos para pets

---

## Cenário

Varejista de e-commerce no segmento de produtos para pets, com base ativa de
aproximadamente 40 mil pedidos por período e ticket médio de R$ 184,98. A operação
crescia em volume, mas sem instrumentação de dados estruturada: 28% dos pedidos não
tinham atribuição de cliente (checkout como convidado) e os canais de aquisição não eram
rastreados de forma consistente.

O time de CRM tomava decisões de retenção com base em intuição e campanhas genéricas.
Não havia modelo preditivo, nem critério objetivo para priorizar quem contatar primeiro.

---

## Desafio

Com uma base diversificada e sem segmentação de risco, o Head de CRM enfrentava três
problemas simultâneos:

1. **Retenção sem foco:** campanhas de win-back disparadas para toda a base, com custo
   alto e taxa de reativação baixa.
2. **Aquisição às cegas:** budget de mídia paga distribuído entre canais sem evidência de
   qual gerava clientes que ficavam — não apenas clientes que compravam uma vez.
3. **Dados com lacunas:** sem saber a extensão dos problemas de qualidade dos dados, o
   time não sabia em quais números confiar.

---

## O que a Conectivo fez

**DIAG-001 — Diagnóstico de dados**
Antes de qualquer modelo, auditamos a base completa. Identificamos cinco problemas de
qualidade: 28% de pedidos sem atribuição de cliente (checkout anônimo), rastreamento
de UTM incompleto em canais pagos, inconsistências de ID entre plataforma de e-mail e
CRM, registros de GMV negativo (devoluções não sinalizadas), e gaps em assinaturas
recorrentes. Cada problema foi documentado com impacto estimado e recomendação de
correção. O cliente recebeu esse relatório antes de qualquer análise preditiva começar.

**RETEN-001 — Modelo de churn scoring**
Treinamos um modelo preditivo sobre o histórico de compras, comportamento RFM e
engajamento por e-mail. Cada cliente ativo recebeu um score de risco e foi alocado em
um dos quatro segmentos de ação (Critical, High, Medium, Low), com playbook de
abordagem específico por segmento.

**AQUIS-002 — Análise de canais de aquisição**
Analisamos 8 canais por cohort retention (D30 a D365) e LTV, produzindo um ranking
objetivo de qualidade de canal com recomendação de realocação de budget.

---

## Resultados

| Indicador | Resultado |
|-----------|-----------|
| Clientes com score de risco | 4.763 (cobertura total da base ativa) |
| Clientes em risco crítico identificados | 2.940 (61,7% da base) |
| AUC-ROC do modelo | 0,96 |
| Precision no Top 20% de risco | 1,0 — zero falsos alarmes na faixa prioritária |
| Canal #1 por LTV + retenção | TikTok (LTV médio R$ 1.109 · retenção D90 86%) |
| Canal com menor ROI | "Other" — recomendado para redução imediata |

O modelo com Precision@Top20% = 1,0 significa que cada real investido nas campanhas
de retenção de alta prioridade vai para clientes genuinamente em risco — sem desperdício
com falsos alarmes.

A análise de canais revelou que TikTok — que recebia o menor budget entre os canais
pagos — produzia os clientes com maior LTV e maior retenção a 90 dias. A realocação de
budget foi recomendada com base em dados, não em suposição.

---

## Próximos Passos

Com os scores ativos e o playbook em mãos, o time de CRM pode:

- Acionar os 2.940 clientes críticos via WhatsApp + CS nos próximos 48h (oferta de 25%
  de desconto + frete grátis)
- Configurar sequência de e-mail personalizado para o segmento High nos próximos 7 dias
- Propor realocação de budget de mídia paga para TikTok e Influencer no próximo trimestre
- Implementar A/B test de criativo em TikTok com controle de LTV aos 90 dias
