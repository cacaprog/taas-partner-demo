## AQUIS-002
# Task Spec: Cohort Analysis por Canal de Aquisição
**Conectivo — Catálogo TaaS · Versão E-commerce / Recorrência**

```
ID:           AQUIS-002
Versão:       1.1.0
Domínio:      Aquisição
ICP:          E-commerce com recorrência (GMV R$5M–50M)
Tier:         1
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes
> e-commerce com recorrência. Substitui o documento base (v1.0.0) para este ICP.
> O que não está explicitamente alterado segue o padrão da versão base.

---

## 1. Problem Statement

> A maioria das operações de e-commerce calcula ROAS por campanha e CAC por canal, mas não enxerga o que acontece com o cliente depois da primeira compra. Um canal com CPL baixo pode estar trazendo clientes que compram uma vez e somem. Outro canal mais caro pode estar trazendo quem vira assinante do clube.

**Esta task responde:** qual canal traz os clientes com maior LTV em 12 e 24 meses — não o canal mais barato para adquirir, mas o que gera mais receita ao longo do tempo.

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | CMO, Head of Performance, Head de E-commerce, CFO |
| **Empresa** | E-commerce com recorrência — GMV R$5M–50M, operação multi-canal |
| **Momento** | CAC crescendo ou margem apertando — pressão por eficiência |
| **Sinal de compra** | Investe em 2+ canais e toma decisões de budget por ROAS de curto prazo, sem olhar para LTV por canal |

---

## 3. Escopo

### O que esta task faz

- Segmenta a base de clientes por canal de aquisição (UTM do primeiro pedido) e constrói cohorts por período de entrada
- Calcula curva de receita acumulada e retenção mês a mês por canal
- Projeta LTV por canal com payback period real e intervalo de confiança
- Identifica o "canal de melhor cliente" — o que traz quem recompra, vira assinante e indica
- Entrega matriz de decisão de alocação de budget com visão de 12 e 24 meses

### O que esta task **não** faz

- Não executa análise de atribuição multi-touch por campanha (ver MÍDIA-001)
- Não configura rastreamento de UTM no GA4 ou plataforma
- Não produz recomendação criativa ou de copy por canal

---

## 4. Input Contract

### 4.1 Inputs obrigatórios — específicos para e-commerce

| Input | Descrição | Formato aceito |
|---|---|---|
| **Histórico de pedidos (24 meses)** | Compras com data, valor, status e customer_id — mínimo 12 meses, ideal 24+ | CSV, Parquet, VTEX export |
| **Canal de aquisição por cliente** | UTM do primeiro pedido por customer_id | CSV (GA4 export ou VTEX integrado) |
| **Investimento mensal por canal** | Gasto histórico por canal no período analisado | CSV, XLSX |
| **Data do primeiro pedido por cliente** | Data da primeira compra | Incluído no histórico de pedidos |

**Campos obrigatórios específicos de e-commerce:**

```
UTM completo no primeiro pedido:
  utm_source, utm_medium, utm_campaign, utm_content
  Se não disponível no pedido: buscar no GA4 via Client ID / User ID
  Taxa de UTM preenchido nos pedidos deve ser documentada no diagnóstico

Dados de aquisição do clube (se aplicável):
  Canal pelo qual o cliente assinou (não apenas comprou)
  Oferta ou promoção usada na primeira assinatura
  Distinção: assinante adquirido via orgânico vs. pago vs. indicação
```

### 4.2 Inputs desejáveis

| Input | Impacto se ausente |
|---|---|
| Dados de indicação (referral) | Canal orgânico por indicação não é identificado — frequentemente canal de melhor LTV em e-commerce |
| Promoção usada na primeira compra | Impossibilita análise de cohort por tipo de oferta de entrada |
| Vertical / categoria da primeira compra | Impossibilita análise de cohort por categoria de entrada |

### 4.3 Tratamento de dados pessoais (LGPD)

- **Remover:** e-mail, nome, CPF, telefone
- **Manter:** `customer_id` anonimizado, datas, valores, canal de aquisição

### 4.4 Formulário de onboarding

```
1. Quais canais de aquisição você opera atualmente?
2. Os UTMs estão configurados nos pedidos da VTEX / plataforma?
   (se não: qual % dos pedidos tem UTM preenchido?)
3. Você tem clube de assinatura? Como o cliente assina — pelo mesmo canal de compra?
4. Qual é o período de histórico disponível?
5. Qual é a principal decisão de budget que esta análise precisa subsidiar?
6. Você tem hipótese de qual canal traz os clientes com maior LTV?
```

---

## 5. Output Specification

### Entregável 1 — Curvas de Receita e Retenção por Canal
**Formato:** PDF + XLSX
**Conteúdo:** curva mês a mês de receita acumulada e taxa de retenção por cohort para cada canal.

**Métricas de cohort por canal — específicas de e-commerce:**

```
Por cohort de aquisição (mês/canal):
  revenue_m1, revenue_m3, revenue_m6, revenue_m12   → curva de receita acumulada
  orders_m3, orders_m6, orders_m12                  → frequência de recompra
  retention_rate_m3, m6, m12                        → % que ainda comprou naquele mês
  payback_period_months                             → mês em que o cohort "pagou" o CAC
  avg_order_value_by_cohort                         → ticket médio cresce com o tempo?
  churn_rate_by_cohort                              → para clubes: quando cada cohort abandona mais
```

### Entregável 2 — Análise de LTV e Payback por Canal
**Formato:** PDF + XLSX

| Canal | CAC médio | LTV 12 meses | LTV 24 meses | Payback (meses) | LTV:CAC |
|---|---|---|---|---|---|
| Google Search | R$ X | R$ X | R$ X | X | X.Xx |
| Meta Ads | R$ X | R$ X | R$ X | X | X.Xx |
| Orgânico / SEO | R$ X | R$ X | R$ X | X | X.Xx |
| E-mail / CRM | R$ X | R$ X | R$ X | X | X.Xx |

**Benchmarks de referência para e-commerce brasileiro (uso interno):**

```
Retention rate M3:     40–60% (cliente comprou novamente em 3 meses)
Retention rate M12:    20–35%
LTV:CAC saudável:      ≥ 3:1 em 12 meses
Payback period típico: 4–8 meses (canais pagos)
Taxa de recompra 90d:  30–50% (varia muito por vertical)

Se o cliente estiver abaixo dos benchmarks:
  o problema está no produto/retenção, não na mídia.
  → Priorizar RETEN-001 antes de realocação de budget.

Se estiver acima:
  o gargalo provavelmente está na aquisição — escalar o que funciona.
```

### Entregável 3 — Matriz de Decisão de Budget
**Formato:** seção no PDF + slide de 1 página
**Conteúdo:** classificação de canais em quatro quadrantes (LTV × CAC) com recomendação de alocação por quadrante.

### Entregável 4 — Relatório Executivo
**Formato:** PDF (máx. 15 páginas)

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada). Estrutura padrão Conectivo.

---

## 6. Acceptance Criteria

### Critérios técnicos
- [ ] Mínimo de 3 canais com cohorts analisados
- [ ] LTV projetado com intervalo de confiança declarado para cada canal
- [ ] Payback period calculado para 100% dos canais com dados suficientes
- [ ] Taxa de cobertura de UTM documentada (% de pedidos com canal identificado)
- [ ] Benchmarks de referência para e-commerce incluídos no relatório como contexto

### Critérios de conformidade
- [ ] Nenhum dado pessoal nos entregáveis
- [ ] Declaração LGPD incluída

### Critérios de entrega
- [ ] Entregáveis via Google Drive com permissão de visualização
- [ ] Handoff com decisor de budget presente
- [ ] Gravação enviada em até 24h

### Critério de aceite formal
- [ ] Confirmação por e-mail em até 5 dias úteis

---

## 7. Cronograma padrão

```
Dia 0    → Contrato assinado + pagamento confirmado
Dia 1    → Formulário de onboarding enviado
Dia 2    → Prazo para inputs

Dia 3–4  → Construção de cohorts + validação e documentação de cobertura de UTM
Dia 5–6  → Cálculo de receita acumulada, retenção, LTV e payback por canal
Dia 7    → Construção da matriz de decisão de budget
Dia 8    → Redação do relatório executivo com benchmarks de e-commerce
Dia 9    → Revisão interna
Dia 10   → Envio dos entregáveis + agendamento do handoff
Dia 12–13 → Sessão de handoff
```

---

## 8. Precificação

| Tier | Condição | Preço-base |
|---|---|---|
| **Standard** | Até 4 canais, UTM configurado na plataforma, histórico 12–24 meses | R$ [X] |
| **Complex** | 5+ canais, UTM fragmentado ou ausente em parte da base, dados de múltiplos sistemas | R$ [1,4X] |
| **Custom** | Análise combinada com atribuição multi-touch (MÍDIA-001) | Sob consulta |

**Forma de pagamento:** 50% antecipado + 50% na entrega.

---

## 9. Protocolos de Exceção

### 9.1 UTM ausente para parte significativa da base
Se mais de 30% dos primeiros pedidos não tiverem UTM identificado, a Conectivo notifica o cliente e propõe: (a) análise com base no subconjunto rastreado, com declaração de limitação, ou (b) engenharia de feature para estimar canal de origem por padrão de comportamento (esforço adicional cobrado).

### 9.2 LTV < CAC em todos os canais
Indicativo de problema sistêmico de retenção — não de aquisição. Documentar no relatório e recomendar RETEN-001 como prioridade antes de qualquer realocação de budget.

### 9.3 Demais protocolos
Ver OPS-RUNBOOK-001 §9.

---

## 10. Dependências e Tasks Subsequentes

```
DIAG-001 (Data Readiness Audit) — recomendado como pré-task
    │
AQUIS-002 (esta task)
    │
    ├──→ MÍDIA-001: Atribuição de Mídia          [aprofundar análise por campanha dentro de cada canal]
    ├──→ EXPAN-001: LTV e Segmentação            [combinar canal de origem com perfil RFM do cliente]
    └──→ EXPAN-002: Demand Sensing               [identificar onde há mais clientes como os do melhor canal]
```

---

## 11. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP E-commerce: input contract com UTM VTEX, métricas de cohort com receita acumulada e retenção, benchmarks de e-commerce brasileiro, documentação de cobertura de UTM |
