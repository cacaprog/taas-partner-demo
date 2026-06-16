## DIAG-001b
# Task Spec: Diagnóstico de Funil
**Conectivo — Catálogo TaaS · Versão B2B SaaS**

```
ID:           DIAG-001b
Versão:       1.1.0
Domínio:      Diagnóstico
ICP:          B2B SaaS (ARR R$2M–20M)
Tier:         2
Status:       Ativo
Atualizado:   2026-05-25
Autor:        Cairo Cananéa
```

> **Nota de versão:** este documento é a versão do Task Spec adaptada para clientes B2B SaaS.
> Substitui o documento base (v1.0.0) para este ICP. O que não está explicitamente alterado
> segue o padrão da versão base.

---

## 1. Problem Statement

> Quando os resultados pioram em uma empresa de SaaS, a tendência é olhar para a ponta visível — MRR, churn, ROAS — e atribuir a causa ao que mudou mais recentemente. Essa lógica raramente leva a uma ação corretiva precisa.

Em B2B SaaS, o problema quase sempre está em duas etapas específicas: a transição de MQL para SQL (funil comercial) e a transição de cliente assinado para cliente ativo usando o produto (funil de onboarding). Uma queda de 15% no MRR pode ser inteiramente explicada por uma queda de 30% na ativação de novos clientes — mas sem mapeamento quantitativo do funil completo, incluindo as etapas de produto, isso nunca aparece.

**Esta task substitui "nossa conversão caiu" por "nossa conversão de MQL para SQL caiu 28% especificamente para leads de topo de funil orgânico, a partir da segunda semana de março" — uma hipótese testável e uma decisão possível.**

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | CMO, Head of Growth, Head of Marketing, CEO |
| **Empresa** | B2B SaaS — ARR R$2M–20M, com CRM e GA4 minimamente configurados |
| **Momento** | Resultados pioraram mas não consegue isolar a causa |
| **Sinal de compra** | Debate interno sobre "o que mudou" sem conclusão; taxa de trial → pago estagnada; onboarding com alta queda |

---

## 3. Escopo

### O que esta task faz

- Mapeia quantitativamente cada etapa do funil de B2B SaaS — da impressão ao cliente ativo usando o produto
- Identifica qual etapa está abaixo do benchmark histórico ou do potencial estimado
- Quantifica o impacto financeiro de cada gap em MRR
- Entrega hipóteses priorizadas por probabilidade para cada gap identificado

**Funil típico de B2B SaaS mapeado nesta task:**

```
Topo:           Impressão → Clique → Lead
Qualificação:   Lead → MQL → SQL
Vendas:         SQL → Oportunidade → Proposta → Fechado ganho
Onboarding:     Fechado → Cliente ativo usando produto (Time to Value)
Expansão:       Cliente ativo → Upgrade / Expansão de seats
```

> **Dois gaps mais comuns em B2B SaaS:**
> 1. MQL → SQL: muitos leads no topo, poucos qualificados (resolvido por AQUIS-001)
> 2. Fechado → Ativo usando produto: cliente assinou mas não ativou (resolvido por RETEN-001 + produto)

**As três perguntas que o diagnóstico responde:**
1. **Onde está o vazamento?** Qual etapa específica tem taxa de conversão abaixo do esperado
2. **Qual é o custo do vazamento?** Impacto em MRR mensal do gap identificado
3. **O que pode estar causando?** Hipóteses priorizadas baseadas nos padrões dos dados

### O que esta task **não** faz

- Não executa os testes das hipóteses levantadas (ver OPS-001)
- Não configura rastreamento ou resolve problemas de tracking
- Não produz análise de criativos ou copy
- Não acessa sistemas do cliente diretamente — trabalha com extrações

---

## 4. Input Contract

### 4.1 Inputs obrigatórios — específicos para B2B SaaS

| Input                                    | Descrição                                                                                | Formato aceito                       |
| ---------------------------------------- | ---------------------------------------------------------------------------------------- | ------------------------------------ |
| **Dados de GA4 ou analytics**            | Sessões, leads, conversões por etapa (inclui eventos de trial se disponível)             | BigQuery export ou CSV               |
| **Dados de CRM com pipeline completo**   | Lead → MQL → SQL → Oportunidade → Fechado, com datas e status — mínimo 90 dias           | CSV, XLSX, HubSpot/Salesforce export |
| **Dados de uso do produto (onboarding)** | Eventos de ativação: primeiro login, feature-chave usada, Time to Value — mínimo 90 dias | Mixpanel / Amplitude / DB próprio    |
| **Dados de investimento em mídia**       | Gasto por canal no período analisado                                                     | CSV, XLSX                            |
| **Definição das etapas do funil**        | Quais são os estágios do pipeline no CRM + o que define um cliente "ativo"               | Formulário de onboarding             |

### 4.2 Inputs desejáveis

| Input | Impacto se ausente |
|---|---|
| Histórico de 12+ meses | Análise de sazonalidade impossibilitada |
| Segmentação por canal em cada etapa | Impossibilita diagnóstico por origem de tráfego |
| NPS/CSAT por etapa do ciclo de vida | Impossibilita correlacionar satisfação com queda de conversão |
| Dados de trial (se houver) | Trial → Paid é a etapa de maior variação e maior impacto em SaaS |

### 4.3 Tratamento de dados pessoais (LGPD)

GA4 e dados de produto são agregados por padrão. CRM: remover PII, manter `account_id` anonimizado, datas e pipeline agregado.

### 4.4 Formulário de onboarding

```
1. Quais são as etapas do seu funil, do primeiro lead ao cliente ativo usando o produto?
2. O que define um cliente "ativado" no seu produto? (primeiro login? uso de feature X? ação Y?)
3. Qual período você quer analisar? (mínimo 90 dias)
4. Qual é a métrica que mais preocupa você agora? (MQL→SQL, trial→pago, ativação, churn)
5. Quando você percebeu a queda? Algo mudou nessa época?
6. Você tem dados de uso do produto disponíveis? Em qual ferramenta? (Mixpanel, Amplitude, logs próprios)
```

---

## 5. Output Specification

### Entregável 1 — Mapa Quantitativo do Funil
**Formato:** PDF + visualização de funil
**Conteúdo:** taxa de conversão por etapa no período analisado vs. período de referência, incluindo etapas de produto (ativação, Time to Value).

**Stage conversion rates incluídas no relatório:**
- Lead → MQL conversion rate
- MQL → SQL conversion rate (+ tempo médio na etapa)
- SQL → Closed Won conversion rate
- Tempo médio de fechamento por segmento (SMB vs. Mid-Market)
- Trial → Paid conversion rate (se self-serve trial disponível)
- Time to Value: dias entre sign-up e primeiro uso de feature-chave

### Entregável 2 — Análise de Gaps e Impacto Financeiro
**Formato:** PDF + XLSX

| Etapa | Conversão atual | Conversão benchmark | Gap (pp) | Impacto em MRR mensal |
|---|---|---|---|---|
| Lead → MQL | X% | X% | -Xpp | R$ X |
| MQL → SQL | X% | X% | -Xpp | R$ X |
| SQL → Fechado | X% | X% | -Xpp | R$ X |
| Fechado → Ativo (TTV) | X% | X% | -Xpp | R$ X |

### Entregável 3 — Hipóteses Priorizadas
**Formato:** seção no PDF
**Conteúdo:** para cada gap significativo, 3 hipóteses priorizadas por probabilidade com evidência dos dados, experimento recomendado e esforço estimado.

Exemplos de hipóteses específicas de B2B SaaS:
- "A queda de MQL→SQL está concentrada em leads de topo orgânico — hipótese: critérios de MQL desatualizados após mudança de ICP"
- "O TTV médio aumentou de 7 para 14 dias — hipótese: mudança no onboarding email sequence reduziu engajamento D1"

### Entregável 4 — Relatório Executivo + Slide Deck
**Formato:** PDF (máx. 12 páginas) + 5 slides

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada). Estrutura padrão Conectivo.

---

## 6. Acceptance Criteria

### Critérios técnicos
- [ ] Todas as etapas do funil declaradas pelo cliente mapeadas quantitativamente — incluindo etapas de produto (ativação, TTV)
- [ ] Benchmark calculado para cada etapa (histórico ou estimado com metodologia declarada)
- [ ] Impacto financeiro calculado em MRR para cada gap com conversão abaixo do benchmark
- [ ] Mínimo de 3 hipóteses priorizadas para o gap principal

### Critérios de conformidade e entrega
- [ ] Nenhum dado pessoal nos entregáveis
- [ ] Entregáveis via Google Drive
- [ ] Handoff com decisor de marketing/growth presente
- [ ] Gravação enviada em até 24h

### Critério de aceite formal
- [ ] Confirmação por e-mail em até 5 dias úteis

---

## 7. Cronograma padrão

```
Dia 0    → Contrato + pagamento
Dia 1    → Onboarding enviado
Dia 2    → Prazo para inputs

Dia 3–4  → Mapeamento e validação dos dados de funil (CRM + produto + analytics)
Dia 5–6  → Cálculo de taxas de conversão por etapa e análise de gaps (incluindo TTV)
Dia 7    → Quantificação de impacto em MRR
Dia 8    → Formulação e priorização de hipóteses + slide deck
Dia 9    → Redação do relatório + revisão interna
Dia 10   → Envio + agendamento do handoff
Dia 12–13 → Sessão de handoff
```

---

## 8. Precificação

| Tier | Condição | Preço-base |
|---|---|---|
| **Standard** | Funil com até 6 etapas (incluindo 1–2 de produto), GA4 + CRM configurados, histórico 90+ dias | R$ [X] |
| **Complex** | Funil com 7+ etapas, dados de produto fragmentados, rastreamento parcial | R$ [1,4X] |
| **Custom** | Multi-produto, múltiplos segmentos (SMB + Enterprise), dados de produto sem instrumentação | Sob consulta |

---

## 9. Protocolos de Exceção

### 9.1 Dados de produto ausentes (sem Mixpanel/Amplitude/logs)
Se as etapas de produto (ativação, TTV) não tiverem dados disponíveis, o diagnóstico cobre apenas as etapas de marketing e vendas. A Conectivo documenta o gap e recomenda instrumentação do produto antes de nova análise.

### 9.2 CRM sem pipeline estruturado
Se os estágios do CRM não refletirem o funil real (ex: todos os leads em "Novo"), o diagnóstico é limitado às etapas com dados disponíveis. Recomendar estruturação do CRM como pré-condição para análise futura.

### 9.3 Demais protocolos
Ver OPS-RUNBOOK-001 §9.

---

## 10. Dependências e Tasks Subsequentes

```
DIAG-001 (Data Readiness Audit) — recomendado como pré-task
    │
DIAG-001b (esta task)
    │
    ├──→ AQUIS-001: Lead Scoring              [se gap estiver na etapa MQL → SQL]
    ├──→ MÍDIA-001: Atribuição de Mídia       [se gap estiver na etapa impressão → lead]
    ├──→ RETEN-001: Churn Prediction          [se gap estiver na etapa pós-ativação ou pós-assinatura]
    └──→ OPS-001: Test & Learn Framework      [para testar hipóteses levantadas no diagnóstico]
```

---

## 11. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP B2B SaaS: funil completo com etapas de produto, input contract com dados de uso, impacto em MRR, hipóteses específicas de SaaS |
