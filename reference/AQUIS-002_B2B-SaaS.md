## AQUIS-002
# Task Spec: Cohort Analysis por Canal de Aquisição
**Conectivo — Catálogo TaaS · Versão B2B SaaS**

```
ID:           AQUIS-002
Versão:       1.1.0
Domínio:      Aquisição
ICP:          B2B SaaS (ARR R$2M–20M)
Tier:         1
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes B2B SaaS.
> Substitui o documento base (v1.0.0) para este ICP. O que não está explicitamente alterado
> segue o padrão da versão base.

---

## 1. Problem Statement

> A maioria das empresas de SaaS calcula CAC de forma agregada. Divide o total investido em marketing pelo número de novos contratos, e usa esse número para avaliar se a aquisição é eficiente. Mas contas de origens diferentes têm comportamentos radicalmente diferentes depois que assinam.

Em B2B SaaS, a pergunta relevante não é "qual canal tem o menor CPL" — é "qual canal traz contas que expandem?" Um canal com CAC alto mas NRR de 120% em 12 meses vale mais do que um canal barato com NRR de 80%.

**Esta task responde:** qual canal traz os melhores contratos — não o mais barato para adquirir, mas o que gera mais Net Revenue Retention em 12 e 24 meses.

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | CMO, Head of Growth, Head of Performance, CFO |
| **Empresa** | B2B SaaS — ARR R$2M–20M, operação de marketing multi-canal |
| **Momento** | CAC crescendo ou margens apertando — pressão por eficiência |
| **Sinal de compra** | Investe em 2+ canais e toma decisões de budget por CPL ou CPA sem olhar para NRR por canal |

---

## 3. Escopo

### O que esta task faz

- Segmenta a base de contas por canal de aquisição e constrói cohorts por período de entrada
- Calcula curva de retenção de MRR mês a mês por canal (não taxa agregada)
- Calcula NRR e GRR por cohort de canal — a métrica central para decisões de budget em SaaS
- Projeta LTV por canal com payback period real e intervalo de confiança
- Identifica o "canal de melhor contrato" — o que traz contas que ficam, expandem e indicam
- Entrega matriz de decisão de alocação de budget com visão de 12 e 24 meses

### O que esta task **não** faz

- Não executa análise de atribuição de campanhas individuais (ver MÍDIA-001)
- Não configura rastreamento de canais no GA4 ou CRM
- Não produz recomendação criativa ou de copy por canal

---

## 4. Input Contract

### 4.1 Inputs obrigatórios — específicos para B2B SaaS

| Input | Descrição | Formato aceito |
|---|---|---|
| **Histórico de contratos (24 meses)** | MRR por conta com datas, plano, upgrades, downgrades e cancelamentos | CSV, XLSX, Stripe export |
| **Canal de aquisição por conta** | Origem do primeiro contrato para cada conta | CRM export (HubSpot/Salesforce) |
| **Investimento mensal por canal** | Gasto histórico por canal no período analisado | CSV, XLSX |
| **Data de aquisição por conta** | Data do primeiro pagamento ou assinatura | Incluído no histórico de contratos |

### 4.2 Inputs desejáveis

| Input | Impacto se ausente |
|---|---|
| Dados de indicação (referral) | Canal orgânico por indicação não é identificado — frequentemente o maior canal em estágios iniciais |
| Dados de uso do produto por canal | Impossibilita análise de adoção e engajamento por canal de origem |
| Segmentação de conta (SMB/Mid-Market) | Impossibilita análise de cohort por segmento dentro do mesmo canal |
| Histórico de QBRs/interações de CS | Impossibilita correlacionar engajamento com CS com NRR por canal |

### 4.3 Tratamento de dados pessoais (LGPD)

- **Remover:** e-mail de contato, nome de pessoa física, CPF
- **Manter:** `account_id` anonimizado, datas, MRR, plano, canal de aquisição

### 4.4 Formulário de onboarding

```
1. Quais canais de aquisição você opera atualmente?
2. Você consegue identificar o canal de origem de cada conta no CRM?
3. Qual é o período de histórico de dados disponível? (mínimo 24 meses ideal)
4. Você tem NRR calculado hoje? Qual é o valor aproximado?
5. Qual é a principal decisão de budget que esta análise precisa subsidiar?
6. Você tem hipótese de qual canal traz as melhores contas em termos de expansão?
```

---

## 5. Output Specification

### Entregável 1 — Curvas de Retenção de MRR por Canal
**Formato:** PDF + XLSX
**Conteúdo:** curva mês a mês de MRR retention por cohort para cada canal de aquisição, com comparação visual entre canais.

**Métricas de cohort incluídas por canal:**

```
Por cohort de aquisição (mês/canal):
  mrr_m1, mrr_m3, mrr_m6, mrr_m12       → evolução de MRR por cohort
  retention_rate_m3, m6, m12             → % de contratos ativos em cada período
  expansion_rate_m6, m12                 → % de contas que fizeram upsell
  nrr_m12                                → Net Revenue Retention por cohort de canal
  payback_period_months                  → mês em que o cohort pagou o CAC
  avg_mrr_per_account                    → ticket médio por cohort (cresce com tempo?)
  churn_month_distribution               → em qual mês os clientes deste canal mais cancelam
```

### Entregável 2 — Análise de LTV, NRR e Payback por Canal
**Formato:** PDF + XLSX

| Canal | CAC médio | LTV 12 meses | LTV 24 meses | NRR 12m | Payback (meses) | LTV:CAC |
|---|---|---|---|---|---|---|
| Google Search | R$ X | R$ X | R$ X | X% | X | X.Xx |
| LinkedIn Ads | R$ X | R$ X | R$ X | X% | X | X.Xx |
| Orgânico / SEO | R$ X | R$ X | R$ X | X% | X | X.Xx |
| Indicação / Referral | R$ X | R$ X | R$ X | X% | X | X.Xx |

**Benchmark de referência para B2B SaaS (ARR R$2M–20M, Brasil):**

```
GRR saudável:          ≥ 85%
NRR saudável:          ≥ 100% (> 110% é excelente)
LTV:CAC saudável:      ≥ 3:1 em 12 meses
Payback period típico: 12–18 meses (canais pagos)
Churn mensal médio:    1.5–3% (acima de 4% é sinal de alerta)

Se NRR < 100%: o problema está na retenção e expansão, não na aquisição.
→ Priorizar RETEN-001 antes de AQUIS-002.
```

### Entregável 3 — Matriz de Decisão de Budget
**Formato:** seção no PDF + slide de 1 página
**Conteúdo:** classificação de canais em quatro quadrantes (NRR × CAC) com recomendação de alocação por quadrante. A pergunta central é "qual canal traz contas que expandem — não apenas que ficam?"

### Entregável 4 — Relatório Executivo
**Formato:** PDF (máx. 15 páginas)

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada). Estrutura padrão Conectivo.

---

## 6. Acceptance Criteria

### Critérios técnicos
- [ ] Mínimo de 3 canais com cohorts analisados
- [ ] NRR e GRR calculados por canal (além de LTV e payback)
- [ ] LTV projetado com intervalo de confiança declarado para cada canal
- [ ] Payback period calculado para 100% dos canais com dados suficientes
- [ ] Benchmarks de referência para SaaS B2B incluídos como contexto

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
Dia 2    → Prazo para recebimento dos inputs

Dia 3–4  → Construção de cohorts e validação de qualidade
Dia 5–6  → Cálculo de MRR retention, NRR, LTV e payback por canal
Dia 7    → Construção da matriz de decisão (quadrante NRR × CAC)
Dia 8    → Redação do relatório executivo com benchmarks SaaS
Dia 9    → Revisão interna
Dia 10   → Envio dos entregáveis + agendamento do handoff
Dia 12–13 → Sessão de handoff
```

---

## 8. Precificação

| Tier         | Condição                                                               | Preço-base   |
| ------------ | ---------------------------------------------------------------------- | ------------ |
| **Standard** | Até 4 canais, histórico 12–24 meses, canal de origem disponível no CRM | R$ [X]       |
| **Complex**  | 5+ canais, canal de origem fragmentado, dados de múltiplos sistemas    | R$ [1,4X]    |
| **Custom**   | Análise combinada com atribuição multi-touch (MÍDIA-001)               | Sob consulta |

**Forma de pagamento:** 50% antecipado + 50% na entrega.

---

## 9. Protocolos de Exceção

### 9.1 Canal de origem ausente para parte da base
Se mais de 30% das contas não tiverem canal de origem identificado, a Conectivo notifica o cliente e propõe: (a) análise com base no subconjunto rastreado, com declaração de limitação, ou (b) engenharia de feature para estimar origem por comportamento de aquisição (esforço adicional cobrado).

### 9.2 NRR < 100% em todos os canais
Indicativo de problema sistêmico de retenção — não de aquisição. Documentar no relatório e recomendar RETEN-001 como prioridade antes de qualquer realocação de budget entre canais.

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
    ├──→ EXPAN-001: LTV e Segmentação            [combinar canal de origem com segmento de conta]
    └──→ EXPAN-002: Demand Sensing               [identificar onde há mais contas como as do melhor canal]
```

---

## 11. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP B2B SaaS: métricas de cohort com NRR/GRR, benchmarks SaaS, unidade por conta, matriz NRR × CAC, protocolo para NRR < 100% |
