# Case Study: E-commerce de Produtos para Pets

**Uma varejista mid-market do segmento pet descobriu que mais da metade da sua base de
clientes estava silenciosamente a caminho da saída — e que o canal em que menos investia
era o que mais retinha.**

---

> "Sabíamos que perdíamos clientes, mas não sabíamos quem, quando ou por quê. Nossa
> abordagem era mandar o mesmo e-mail para todo mundo e torcer. Hoje eu sei exatamente
> quais clientes precisam de atenção essa semana — e quanto custa não agir."
> — Head de CRM, e-commerce de produtos para pets

---

## Cenário

E-commerce de produtos para pets com ~40 mil pedidos/período e ticket médio de R$ 184,98.
Crescia em volume, mas sem instrumentação: 28% dos pedidos sem atribuição de cliente e
canais de aquisição não rastreados consistentemente. O time de CRM decidia retenção por
intuição, sem modelo preditivo ou critério objetivo.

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
Auditamos a base completa antes de qualquer modelo. Problemas críticos: 28% de pedidos sem
atribuição de cliente, UTM incompleto em canais pagos, inconsistências de ID entre
plataformas. Cada problema documentado com impacto estimado e recomendação de correção.
O cliente entrou na fase analítica sabendo exatamente o que podia confiar — e o que precisava corrigir primeiro.

**RETEN-001 — Modelo de churn scoring**
Treinamos um modelo preditivo sobre o histórico de compras, frequência e valor de
compras, e engajamento por e-mail. Cada cliente ativo recebeu um score de risco e foi
alocado em um dos quatro segmentos de ação (Critical, High, Medium, Low), com playbook
de abordagem específico por segmento.
Pela primeira vez, o time sabia quem ligar, quando ligar e com qual argumento.

**AQUIS-002 — Análise de canais de aquisição**
Analisamos 8 canais por taxa de retenção de clientes nos primeiros 30 a 365 dias após a
primeira compra e LTV, produzindo um ranking objetivo de qualidade de canal com
recomendação de realocação de budget.
O ranking substituiu achismo por evidência na hora de distribuir o budget.

---

## Resultados

| Indicador | Resultado |
|-----------|-----------|
| Clientes com score de risco | 4.763 (cobertura total da base ativa) |
| Clientes em risco crítico identificados | 2.940 (61,7% da base) |
| AUC-ROC do modelo | 0,96 — o modelo distingue clientes em risco de clientes saudáveis com precisão de 96% |
| Precision no Top 20% de risco | 1,0 — zero falsos alarmes na faixa prioritária |
| Canal #1 por LTV + retenção | TikTok (LTV médio R$ 1.109 · retenção D90 86%) |
| Canal com menor ROI identificado | Canais sem rastreamento consistente — recomendado descontinuar budget |

*Resultados obtidos sobre base sintética de demonstração; valores reais variam conforme qualidade e volume dos dados do cliente.*

Precision@Top20% = 1,0 significa zero desperdício: cada real de retenção vai para clientes genuinamente em risco. TikTok, com o menor budget, gerava os clientes de maior LTV — justificando realocação imediata.

---

## Próximos Passos

Com os scores ativos e o playbook em mãos, o time de CRM pode:

- Acionar os 2.940 clientes críticos via WhatsApp nos próximos 48h (oferta de 25%
  de desconto + frete grátis)
- Configurar sequência de e-mail para o segmento High nos próximos 7 dias
- Realocação de budget de mídia paga para TikTok no próximo trimestre
