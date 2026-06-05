# Case Study: Empresa B2B SaaS

**Uma empresa B2B SaaS queria saber quais leads priorizar. A plataforma respondeu com
algo mais valioso: um diagnóstico honesto de por que ainda não era possível saber — e
o que fazer enquanto isso.**

---

> "Nossa definição de MQL era manual e subjetiva. O SDR (representante de vendas) priorizava pela intuição.
> Quando vimos o modelo bloqueado automaticamente com AUC de 0,56, foi chocante —
> mas era exatamente o que precisávamos ouvir. A plataforma não nos deixou tomar
> decisões com dados ruins."
> — VP de Vendas, empresa B2B SaaS

---

## Cenário

Empresa de software B2B em estágio de crescimento, com ARR entre R$ 2M e R$ 20M e
280 contas ativas. O CRM (HubSpot) estava bem alimentado desde início de 2025, mas o
critério de qualificação de leads (MQL) era baseado em cinco regras manuais — cargo,
tamanho de empresa, solicitação de demo, abertura de e-mail, visita à página de preços.

O VP de Vendas suspeitava que esse critério não diferenciava bem leads que convertem
dos que não convertem, e que canais de inbound provavelmente superavam o cold outbound
em taxa de conversão — mas não tinha dados para fundamentar essa hipótese.

---

## Desafio

Três problemas encadeados sem solução objetiva:

1. **Priorização sem fundamento:** O SDR dedicava tempo igual a leads com probabilidades
   de conversão completamente diferentes.
2. **Budget de marketing sem âncora:** Sem saber quais canais geravam leads que
   convertiam, era impossível alocar verba com base em qualidade — apenas em volume.
3. **Churn de contas sem previsibilidade:** Com 280 contas ativas, uma saída não
   antecipada representava impacto material no ARR, sem qualquer alerta precoce.

---

## O que a Conectivo fez

**DIAG-001 — Diagnóstico de dados**
Auditamos a base de contas, produto e leads. Os dados passaram no Gate 1 sem ressalvas —
estrutura consistente e bem alimentada desde a migração para o HubSpot. Esse resultado
confirmou algo importante: a hipótese do VP sobre o MQL não era um problema de dados.
Era um problema de modelo — que ainda precisava de mais histórico para ser resolvido.
Essa clareza poupou semanas de trabalho em cima de um modelo que, com os dados disponíveis, nunca entregaria valor real.

**RETEN-001 — Modelo de churn de contas**
Treinamos um modelo de churn específico para a dinâmica B2B SaaS com 280 contas ativas.
Das 280 contas, 61 (21,8%) foram classificadas como risco crítico, com playbook de ação
imediata para o time de Customer Success. Antes dessa análise, o CS não tinha critério
objetivo para priorizar qual conta ligar primeiro numa segunda-feira de manhã.

**AQUIS-001 — Lead scoring (resultado: bloqueado automaticamente)**
Treinamos um modelo de lead scoring sobre 1.800 leads e 303 conversões (16,8% de taxa).
O modelo foi avaliado nos Gates de qualidade internos antes de qualquer entrega.

**O Gate 3 bloqueou a entrega.**

AUC-ROC de 0,56 — equivalente a uma escolha aleatória, sem capacidade de distinguir quem vai comprar de quem não vai. Com apenas ~14 meses de histórico e 303 conversões, o dataset não tinha volume
suficiente para um modelo supervisionado robusto. A entrega foi bloqueada
automaticamente. Um arquivo de score foi gerado para revisão interna, mas não foi
disponibilizado ao cliente.
O cliente soube imediatamente o que aconteceu, por que aconteceu, e o que é necessário para que o modelo seja viável — sem ter tomado nenhuma decisão com base em dados insuficientes.

O diagnóstico chegou junto com a solução: acumular mais histórico (alvo: 18–24 meses,
500+ conversões) e retomar em 6–8 meses.

---

## Resultados

| Indicador | Resultado |
|-----------|-----------|
| Contas em risco crítico de churn | 61 contas (21,8% da base) — playbook ativo |
| Lead scoring | Bloqueado — AUC 0,56, abaixo do limiar de qualidade |
| Transparência ao cliente | Diagnóstico documentado com causa e critério de retomada |
| Proteção entregue | SDRs não tomaram decisões com base num modelo inválido — nenhum score ruim foi entregue como funcional |

*Resultados obtidos sobre base sintética de demonstração; valores reais variam conforme qualidade e volume dos dados do cliente.*

O VP recebeu dois resultados: um modelo de churn funcional com ação imediata para 61
contas críticas, e um diagnóstico honesto de por que o lead scoring ainda não era
viável — com o caminho claro para quando seria.

**O bloqueio foi a entrega mais valiosa.** Uma plataforma que entrega um modelo com
AUC 0,56 como se fosse funcional causaria dano real: SDRs priorizando leads errados,
budget mal alocado, confiança na análise erodida. A decisão de não entregar protegeu
o cliente de uma decisão pior do que não ter modelo nenhum.

---

## Próximos Passos

Com o churn scoring ativo e o diagnóstico documentado, o cliente definiu:

- CS aciona as 61 contas críticas com protocolo de health check nas próximas 48h
- VP usa o diagnóstico do AQUIS-001 para justificar investimento em volume de leads
- Retomada do lead scoring em 6–8 meses, com dataset ampliado
- Análise qualitativa manual de conversões por canal como proxy interim (inbound vs. outbound)
