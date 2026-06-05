## RETEN-001
# Task Spec: Churn Prediction + Win-Back
**Conectivo — Catálogo TaaS · Versão B2B SaaS**

```
ID:           RETEN-001
Versão:       1.1.0
Domínio:      Retenção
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

> Churn em B2B SaaS raramente é uma surpresa para o cliente. Para a empresa, quase sempre é. A conta foi esfriando — o DAU caiu, os usuários pararam de usar features-chave, o último QBR foi há quatro meses — e o CS só soube quando o cliente enviou e-mail pedindo para cancelar.

O custo não é só o MRR perdido. É o CAC já gasto que virou despesa sem retorno, é a renovação que poderia ter sido salva com uma call de feature adoption três semanas antes. Em B2B SaaS, churn de contrato é um evento pontual — mas os sinais de risco são contínuos e detectáveis.

Além disso, toda empresa de SaaS tem uma base de ex-clientes subaproveitada. Clientes que saíram por motivo recuperável — corte de budget, pausa de projeto, problema técnico que já foi resolvido — nunca foram reabordados de forma inteligente.

**Esta task entrega dois modelos conectados:** predição antecipada de churn de contrato com 60–90 dias de antecedência, e segmentação de win-back por probabilidade de reativação e motivo de saída.

---

## 2. Quem é o comprador ideal desta task

| Critério | Perfil |
|---|---|
| **Cargo** | Head de CS, VP of Customer Success, CMO, Head of Growth |
| **Empresa** | B2B SaaS — ARR R$2M–20M, pós product-market fit |
| **Base de contas** | Mínimo 200 contas ativas com histórico de 12+ meses |
| **Modelo de receita** | Assinatura mensal ou anual com renovação formal |
| **Stack** | HubSpot ou Salesforce + Intercom/Mixpanel + Stripe/RecorrePay |
| **Momento** | Churn de contrato acelerando; MRR em risco crescendo; CS descobre cancelamentos de surpresa |
| **Sinal de compra** | "O CS só fica sabendo quando o cliente já decidiu sair" ou "temos muitos ex-clientes que nunca reativamos" |

---

## 3. Escopo

### O que esta task faz

**Modelo de churn prediction (foco em churn de contrato):**
- Detecta, com 60–90 dias de antecedência, quais contas têm maior probabilidade de não renovar — priorizando contas com renovação iminente e score de risco alto
- Para cada conta em risco: score de probabilidade, tier de risco, principais sinais detectados (queda de DAU, queda de adoção de features, ausência de QBR, tickets críticos abertos), data de renovação e ação recomendada específica (QBR urgente, call de feature adoption, escalada para AE)
- Score file formatado para routing automático por CS owner no CRM

**Modelo de win-back:**
- Segmenta ex-clientes por probabilidade de reativação e motivo de saída
- Classifica em quatro segmentos com estratégia, canal e timing distintos por segmento
- Foco em ex-clientes recentes (< 12 meses) — taxa de reativação cai drasticamente após este período em B2B SaaS

### O que esta task **não** faz

- Não executa as intervenções de retenção ou win-back (ver IA-001)
- Não configura fluxos de automação de marketing ou CRM
- Não acessa sistemas do cliente diretamente — trabalha com extrações
- Não substitui estratégia de Customer Success ou gestão de conta

---

## 4. Input Contract

> A task só inicia após validação dos inputs obrigatórios.

### 4.1 Inputs obrigatórios — específicos para B2B SaaS

| Campo | Fonte | Formato | Observação |
|---|---|---|---|
| **Histórico de contratos (24 meses)** | CRM / financeiro | CSV, XLSX | `account_id`, `mrr`, `plan`, `start_date`, `renewal_date`, `status`, `cancel_date` |
| **Dados de uso do produto (12 meses)** | Mixpanel / Amplitude / DB próprio | CSV, Parquet | `account_id`, `date`, `dau`, `feature_events`, `last_login` |
| **Pipeline de CRM (12 meses)** | HubSpot / Salesforce | CSV | `deal_id`, `account_id`, `stage`, `amount`, `close_date`, `lead_source` |
| **Tickets de suporte (12 meses)** | Intercom / Zendesk | CSV | `account_id`, `date`, `status`, `category`, `priority` |

> **Nota sobre dados de uso do produto:** em B2B SaaS, a maior parte do sinal preditivo de churn vem do produto, não do CRM. Se os dados de uso não estiverem disponíveis, o poder preditivo do modelo é significativamente reduzido — isso será comunicado ao cliente antes do início.

### 4.2 Inputs desejáveis

| Campo | Por que agrega |
|---|---|
| NPS/CSAT histórico por conta | Quando disponível, é o preditor de churn mais direto |
| Número de usuários ativos por conta | Queda de usuários ativos = desengajamento da conta |
| Feature adoption flags | Features críticas sendo usadas ou abandonadas |
| Interações com CS (QBRs, EBRs) | Contas sem contato recente têm risco maior |
| Histórico de expansão/contração | Conta que já fez upsell tem menor risco; downgrade é preditor de churn |
| Segmento / vertical da conta | Churn varia por segmento — feature relevante no modelo |

### 4.3 Definição de churn para B2B SaaS

> Em B2B SaaS existem três tipos de churn com dinâmicas diferentes. Esta task modela o Tipo A por padrão. Os demais são incorporados conforme disponibilidade de dados.

```
Tipo A — Churn de contrato (modelado por padrão):
  Label: contrato não renovou na data de renovação
  Janela de predição: 60–90 dias antes da data de renovação
  Particularidade: a data de renovação é conhecida — o modelo prioriza
                   contas cuja renovação está próxima E têm score alto de risco

Tipo B — Churn de downgrade (contração de MRR):
  Label: conta reduziu o plano ou número de seats
  Modelado como feature no modelo de Tipo A (downgrade recente é preditor de cancelamento)

Tipo C — Churn silencioso (não usa, mas ainda paga):
  Sem label direto — detectado por queda de uso para próximo de zero
  Adicionado como filtro de risco iminente se o cliente tem > 500 contas e dados de uso
```

### 4.4 Tratamento de dados pessoais (LGPD)

A unidade de análise é a **conta (empresa)**, não o contato individual. Dados de uso são agregados por `account_id`.

- **Remover:** nome de contato, e-mail, CPF, telefone
- **Substituir por:** `account_id` anonimizado (hash SHA-256)
- **Manter:** datas, valores de MRR, flags de uso, status de contrato, segmentos, `renewal_date`, `account_segment`, `cs_owner` (campo de routing — sem dado pessoal)

### 4.5 Formulário de onboarding

```
1. Como você define churn no seu negócio? (não renovação, downgrade, ou ambos?)
2. Qual é o MRR atual e qual é a taxa de churn mensal que você observa?
3. Você tem dados de uso do produto (login, feature usage) por conta? Em qual ferramenta?
4. Com que frequência o CS tem contato ativo com as contas? (QBR trimestral, mensal, etc.)
5. Você tem dados de motivo de cancelamento registrados para ex-clientes?
6. Quem vai operar o output do modelo? (head de CS, CS analyst, time de vendas?)
```

---

## 5. Output Specification

### Entregável 1 — Modelo de Churn Prediction
**Formato:** modelo serializado (.pkl) + score file (.csv)

**Score file — colunas padrão + adaptações B2B SaaS:**

| Coluna | Descrição |
|---|---|
| account_id | ID anonimizado da conta |
| account_name | Nome da empresa (para identificação rápida pelo CS) |
| mrr | Valor do contrato em MRR (ordenar lista de ação por impacto financeiro) |
| renewal_date | Data de renovação do contrato |
| days_until_renewal | Dias restantes para a renovação |
| churn_probability | Probabilidade de não renovar (0.0–1.0) |
| risk_tier | critical / high / medium / low |
| top_risk_signal_1 | Principal sinal de risco detectado (ex: "DAU caiu 60% em 30d") |
| top_risk_signal_2 | Segundo sinal |
| top_risk_signal_3 | Terceiro sinal |
| dau_trend | growing / stable / declining / inactive |
| account_segment | SMB / Mid-Market / Enterprise |
| cs_owner | Responsável de CS pela conta (campo para routing de tarefa no CRM) |
| recommended_action | Ação específica recomendada (ex: "QBR urgente", "feature adoption call", "escalada para AE") |
| score_date | Data de geração do score |

> **Sobre `recommended_action`:** em B2B SaaS, a ação não é apenas "enviar e-mail". O CS precisa saber se deve agendar QBR, fazer call de feature adoption, escalar para o AE para renegociar contrato, ou acionar o produto para bug crítico. A ação é derivada dos top signals do modelo — não genérica.

### Entregável 2 — Dashboard Operacional de Churn
**Formato:** link de dashboard (Looker Studio ou similar)
**Conteúdo:**
- Visão geral: total de contas por tier de risco, evolução semanal
- Lista priorizada de contas `critical` e `high` para ação imediata, ordenada por MRR × probabilidade
- Contas com renovação nos próximos 60 dias cruzadas com score de risco
- KPIs de retenção: GRR atual, NRR atual, MRR em risco nos próximos 90 dias, MRR já salvo por intervenção
- Histórico de score por conta (para CS acompanhar evolução)

### Entregável 3 — Segmentação de Win-Back
**Formato:** segmentação (.csv) + relatório de segmentos (.pdf)

| Segmento | Critério | Abordagem | Canal |
|---|---|---|---|
| Ex-clientes recentes — motivo recuperável | Churnou há < 6 meses; cancel_reason em ["preço", "budget", "pausa de projeto"] | Contato direto do AE original + oferta de retorno com condições especiais | E-mail personalizado do AE + LinkedIn |
| Ex-clientes por insatisfação resolvida | Churnou há < 12 meses; motivo foi problema técnico ou feature ausente que já foi resolvido | E-mail de produto: "você pediu X, entregamos — quer dar uma nova chance?" | E-mail de produto (não de vendas) |
| Ex-clientes perdidos para concorrente | Churnou há < 12 meses; foi para concorrente específico | Monitorar problemas do concorrente — acionar quando há gatilho externo | LinkedIn + e-mail apenas com gatilho |
| Suprimir | Churnou há > 12 meses OU encerramento de empresa OU LTV histórico < R$3.000 | Nenhuma ação ativa | — |

### Entregável 4 — Relatório Técnico e Executivo
**Formato:** PDF (máx. 20 páginas)
**Conteúdo:**
- MRR em risco detectável com 60–90 dias de antecedência (vs. descoberta atual)
- Performance do modelo: AUC-ROC, Precision no segmento de alto MRR, Recall de contas com renovação < 60 dias — com interpretação executiva em linguagem de negócio
- Análise dos principais sinais preditivos de churn na base do cliente
- GRR e NRR atuais vs. potencial com ação proativa nos próximos 90 dias
- Estimativa de receita recuperável da base inativa via win-back (segmentos 1 e 2)

### Entregável 5 — Sessão de Handoff
**Formato:** videochamada de 75 minutos (gravada com consentimento)
**Estrutura:**
- 20 min: walkthrough do modelo, interpretação do score file e do dashboard
- 20 min: apresentação dos segmentos de win-back e recomendações por segmento
- 20 min: integração com o processo operacional do CS (como criar tasks no CRM, quem age em qual tier)
- 15 min: Q&A + próximos passos

---

## 6. Acceptance Criteria

### Critérios técnicos — calibrados para B2B SaaS

| Critério                                 | Threshold                                                              |
| ---------------------------------------- | ---------------------------------------------------------------------- |
| AUC-ROC                                  | ≥ 0.75                                                                 |
| F1-score                                 | ≥ 0.65                                                                 |
| Precision no segmento de alto MRR        | ≥ 0.72                                                                 |
| Recall de contas com renovação < 60 dias | ≥ 0.80                                                                 |
| Cobertura de contas ativas               | ≥ 90% (contas sem dados de uso suficientes são flagadas separadamente) |

### Critérios de conformidade
- [ ] Score file contém apenas `account_id` anonimizado — sem nome de contato individual, e-mail ou CPF
- [ ] Relatório contém apenas métricas agregadas por segmento
- [ ] Declaração de tratamento de dados conforme LGPD incluída

### Critérios de entrega
- [ ] Dashboard acessível com permissão de visualização para o cliente
- [ ] Score file em formato pronto para importação no CRM do cliente (HubSpot ou Salesforce)
- [ ] Sessão de handoff realizada com head de CS ou VP of CS presente
- [ ] Gravação enviada em até 24h

### Critério de aceite formal
- [ ] Cliente confirma aceite por e-mail em até 5 dias úteis após o handoff

---

## 7. Cronograma padrão

```
Dia 0    → Contrato assinado + pagamento confirmado
Dia 1    → Formulário de onboarding enviado
Dia 2    → Prazo limite para recebimento dos inputs obrigatórios

Dia 3–4  → EDA, validação de qualidade, definição de label de churn e tipos (A/B/C)
Dia 5–6  → Feature engineering com features de uso, contrato, suporte e CS + modelagem
Dia 7    → Acceptance Gate: verificar todos os 5 thresholds calibrados para SaaS
Dia 7–8  → Segmentação de win-back por motivo de saída
Dia 8–9  → Construção do dashboard + geração do score file com colunas SaaS
Dia 9    → Redação do relatório executivo em linguagem de MRR/NRR/GRR
Dia 10   → Revisão interna + envio dos entregáveis
Dia 12–13 → Sessão de handoff
```

---

## 8. Precificação

| Tier         | Condição                                                                                              | Preço-base   |
| ------------ | ----------------------------------------------------------------------------------------------------- | ------------ |
| **Standard** | Até 1.000 contas ativas, dados de uso disponíveis, histórico 12–24 meses                              | R$ [X]       |
| **Complex**  | 1.000–10.000 contas, dados fragmentados, múltiplos planos ou produtos                                 | R$ [1,4X]    |
| **Custom**   | 10.000+ contas, múltiplos modelos por segmento (SMB vs. Enterprise), integração com CRM em tempo real | Sob consulta |

**Forma de pagamento:** 50% antecipado + 50% na entrega (antes do handoff).

**Re-scoring:** o modelo envelhece em 90 dias. Re-scoring contratado separadamente com tier reduzido.

---

## 9. Protocolos de Exceção

### 9.1 Dados de uso do produto ausentes
Se o cliente não tiver dados de uso do produto (Mixpanel, Amplitude, logs próprios), o modelo opera apenas com dados de CRM e suporte. O poder preditivo é reduzido — comunicar ao cliente antes de iniciar com estimativa de impacto no AUC-ROC esperado. Oferecer alternativa: (a) prosseguir com limitação documentada, ou (b) aguardar instrumentação do produto (prazo estimado pelo cliente).

### 9.2 AUC-ROC abaixo do acceptance criteria
Se o modelo não atingir AUC-ROC ≥ 0.75 após 3 iterações:
1. Registrar análise de causa (geralmente: poucos eventos de churn, dados de uso ausentes, ou base muito heterogênea)
2. Oferecer ao cliente: (a) regras heurísticas de risco baseadas em sinais observáveis, ou (b) extensão de 5 dias para coleta de dados adicionais
3. Nunca entregar modelo abaixo do gate sem alinhamento explícito com o cliente

### 9.3 Base de contas insuficiente (< 200 contas ativas)
Notificar o cliente e oferecer: (a) cancelamento com reembolso integral, ou (b) execução com dados disponíveis com relatório explicitando limitações e horizonte para revisão.

### 9.4 Demais protocolos
Ver OPS-RUNBOOK-001 §9.

---

## 10. Dependências e Tasks Subsequentes

```
DIAG-001 (Data Readiness Audit) — recomendado como pré-task
    │
RETEN-001 (esta task)
    │
    ├──→ IA-001: Agente de Monitoramento de Churn    [automação das intervenções com lógica de conta SaaS]
    ├──→ EXPAN-001: LTV e Segmentação               [identificar contas com potencial de expansão]
    └──→ OPS-001: Test & Learn Framework            [testar eficácia das ações de retenção por segmento]
```

---

## 11. Registro de Versões

| Versão | Data | Alteração |
|---|---|---|
| 1.0.0 | 2026-05-25 | Versão inicial (base) |
| 1.1.0 | 2026-05-25 | Adaptação para ICP B2B SaaS: input contract, feature engineering, acceptance gate, score file e win-back |
