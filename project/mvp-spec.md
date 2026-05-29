# MVP Spec — Plataforma Interna de Execução de Mini-Cases Design Partner
**Conectivo TaaS · Spec Driven Design**

```
ID:           MVP-SPEC-001
Versão:       1.0.0
Status:       Draft para revisão
Data:         2026-05-28
Autor:        Cairo Cananéa
Escopo:       Execução interna dos 3 mini-cases Design Partner (Pet · Moda · B2B SaaS)
Horizonte:    MVP funcional em 6 semanas
```

---

## 0. Contexto e Motivação

Este documento especifica o design de sistema de um MVP interno para executar e gerenciar os três mini-cases do programa Design Partner. Os casos são:

| Case | Vertical | Tasks contratadas | Valor DP |
|---|---|---|---|
| **DP-PET-001** | E-commerce Pet (recorrência) | DIAG-001 + RETEN-001 + AQUIS-002 | R$ 16.730 |
| **DP-MODA-001** | E-commerce Moda | DIAG-001 + RETEN-001 + EXPAN-001 | R$ 19.950 |
| **DP-SAAS-001** | B2B SaaS | DIAG-001 + AQUIS-001 + RETEN-001 | R$ 19.950 |

O MVP tem dois propósitos simultâneos:

1. **Operacional:** garantir a execução dos mini-cases com qualidade, rastreabilidade e dentro do prazo (20 dias úteis por case).
2. **Produto:** gerar a infraestrutura de observação que vai alimentar o refinamento do catálogo TaaS — acceptance criteria reais, pontos de fricção de dados, benchmarks de performance de modelo.

> Este spec não descreve a plataforma do cliente. Descreve a plataforma **interna de Cairo** para executar as tasks.

---

## 1. Princípios de Design do Sistema

```
P1 — Spec-first, code-second
     Nenhum componente é desenvolvido antes de seu contrato de interface
     (schema de input/output) estar documentado e aprovado.

P2 — Cada case é uma instância isolada
     Dados, modelos e outputs de um case nunca contaminam outro.
     Isolamento físico (diretórios) e lógico (namespacing).

P3 — Rastreabilidade como produto
     Toda decisão de modelagem, anomalia de dados e desvio de prazo
     é registrada de forma estruturada — não em comentário de código.

P4 — Entregável ≠ artefato de processo
     Notebooks, scripts e logs são artefatos internos.
     O cliente recebe apenas outputs com contrato de qualidade declarado.

P5 — QA computacional, não manual
     Nenhum check de qualidade depende de verificação visual subjetiva.
     Toda validação crítica é codificada como assertion com threshold explícito.

P6 — Feedback loop estruturado
     Cada case gera um registro de aprendizado padronizado que alimenta
     o refinamento do catálogo de tasks.
```

---

## 2. Arquitetura do Sistema MVP

### 2.1 Visão de Alto Nível

```
┌─────────────────────────────────────────────────────────────────┐
│                     PLATAFORMA MVP INTERNA                       │
│                                                                   │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────┐         │
│  │  CASE RUNNER  │   │  DATA LAYER  │   │  OUTPUT HUB  │         │
│  │               │   │               │   │               │         │
│  │  Task State   │   │  Ingestion    │   │  Score Files  │         │
│  │  Manager      │   │  Validation   │   │  Dashboards   │         │
│  │  Timeline     │   │  Transform    │   │  Reports      │         │
│  │  Tracker      │   │  Storage      │   │  Handoff Pack │         │
│  └──────┬────────┘   └──────┬────────┘   └──────┬────────┘         │
│         │                   │                   │                   │
│         └───────────────────┼───────────────────┘                   │
│                             │                                       │
│                    ┌────────▼────────┐                             │
│                    │   QA LAYER       │                             │
│                    │                  │                             │
│                    │  Schema Guards   │                             │
│                    │  Quality Gates   │                             │
│                    │  Acceptance Chk  │                             │
│                    └──────────────────┘                             │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 Estrutura de Diretórios

```
conectivo-mvp/
│
├── cases/
│   ├── dp-pet-001/
│   │   ├── README.md
│   │   ├── spec/
│   │   │   ├── task-spec-DIAG-001.md       # Cópia imutável da spec
│   │   │   ├── task-spec-RETEN-001.md
│   │   │   ├── task-spec-AQUIS-002.md
│   │   │   └── input-contract.md           # Checklist preenchido no onboarding
│   │   ├── data/
│   │   │   ├── raw/          # gitignored — dados como recebidos
│   │   │   ├── interim/      # dados limpos, não finais
│   │   │   └── processed/    # datasets prontos para modelagem
│   │   ├── notebooks/        # exploração interna — nunca entregáveis
│   │   ├── src/              # código modular de produção
│   │   ├── models/           # artefatos serializados (pkl, joblib)
│   │   ├── outputs/          # entregáveis finais (score files, relatórios)
│   │   ├── qa/               # logs de validação, quality gate reports
│   │   └── feedback/         # registro pós-entrega do Design Partner
│   │
│   ├── dp-moda-001/          # estrutura idêntica
│   └── dp-saas-001/          # estrutura idêntica
│
├── shared/
│   ├── schemas/              # contratos de schema reutilizáveis
│   ├── validators/           # funções de validação compartilhadas
│   ├── templates/            # templates de output (dashboards, relatórios)
│   └── benchmarks/           # benchmarks internos por task type
│
├── tracker/
│   ├── cases.yaml            # estado atual de cada case (fase, datas, alertas)
│   └── learnings.md          # registro consolidado de aprendizados MVP
│
└── scripts/
    ├── new-case.sh           # bootstraps estrutura de um novo case
    ├── validate-inputs.py    # valida inputs contra o input-contract
    └── quality-gate.py       # roda os gates de QA de um case
```

---

## 3. Módulos do Sistema

---

### MÓDULO 1 — Case Runner (Gerenciamento de Estado)

**Responsabilidade:** controlar o ciclo de vida de cada case, do onboarding ao feedback pós-entrega.

#### 3.1.1 Máquina de Estados por Case

```
ONBOARDING → DATA_RECEIVED → DIAG_IN_PROGRESS → DIAG_DELIVERED
           → TASKS_KICKOFF → TASKS_IN_PROGRESS → QA_REVIEW
           → HANDOFF → FEEDBACK_SCHEDULED → CASE_CLOSED
           
Estados de exceção:
  → DATA_BLOCKED     # inputs não chegaram no prazo
  → QA_FAILED        # quality gate reprovado — retrabalho necessário
  → SCOPE_CHANGE     # mudança de escopo requer aditivo
```

#### 3.1.2 Schema: `cases.yaml`

```yaml
cases:
  - id: dp-pet-001
    vertical: ecommerce-pet
    client_slug: [anonimizado internamente]
    status: DIAG_IN_PROGRESS
    tasks:
      - id: DIAG-001
        status: in_progress
        started_at: "2026-06-02"
        deadline: "2026-06-16"
        delivered_at: null
      - id: RETEN-001
        status: pending
        depends_on: DIAG-001
        deadline: "2026-06-30"
      - id: AQUIS-002
        status: pending
        depends_on: DIAG-001
        deadline: "2026-06-30"
    payment:
      step_1: { amount: 2450, status: received, date: "2026-06-01" }
      step_2: { amount: 7140, status: pending }
      step_3: { amount: 7140, status: pending }
    alerts: []
    notes: ""
```

#### 3.1.3 Alertas automáticos (lógica de `tracker/`)

| Condição | Alerta gerado |
|---|---|
| Input não recebido em D+2 | `DATA_DELAY — contatar cliente` |
| Task com ≤ 2 dias úteis para deadline sem entrega | `DEADLINE_RISK — revisar progresso` |
| QA Gate reprovado | `QA_FAILED — verificar threshold: {campo}` |
| DIAG-001 entregue | `KICKOFF_TRIGGER — iniciar tasks principais, solicitar pagamento etapa 2` |
| Tasks principais entregues | `HANDOFF_TRIGGER — agendar sessão de handoff, solicitar pagamento etapa 3` |

---

### MÓDULO 2 — Data Layer (Ingestão, Validação e Transformação)

**Responsabilidade:** receber os dados brutos do cliente, validar contra o input-contract, transformar para os formatos usados na modelagem.

#### 3.2.1 Input Contract — Estrutura Genérica

Todo input-contract.md de um case tem o seguinte formato:

```markdown
# Input Contract — {CASE_ID}
Data de preenchimento: {DATE}
Preenchido por: Cairo Cananéa

## Fontes declaradas vs. recebidas

| Fonte | Formato esperado | Recebida? | Qualidade | Notas |
|---|---|---|---|---|
| Pedidos (VTEX export) | CSV/XLSX | ✅/❌ | OK/RISCO | ... |
| ESP events (Klaviyo) | CSV/JSON | ✅/❌ | OK/RISCO | ... |
| GA4 (export BigQuery) | CSV | ✅/❌ | OK/RISCO | ... |

## Campos críticos verificados

| Campo | Presente? | % preenchido | Threshold mínimo | Aprovado? |
|---|---|---|---|---|
| customer_id | ✅/❌ | XX% | 60% | ✅/❌ |
| order_date | ✅/❌ | XX% | 99% | ✅/❌ |
| ...

## Decisão de viabilidade

[ ] APROVADO — tasks principais podem iniciar
[ ] APROVADO COM RESSALVAS — iniciar com {ajuste necessário}
[ ] BLOQUEADO — requisito crítico ausente: {detalhe}
```

#### 3.2.2 Schemas por Fonte de Dados

**E-commerce (Pet + Moda):**

```python
# shared/schemas/ecomm_orders.py

ORDERS_SCHEMA = {
    "required_columns": [
        "order_id",          # str, unique
        "customer_id",       # str, nullable (guest checkout tracking)
        "customer_email",    # str
        "order_date",        # datetime
        "order_status",      # str: completed | cancelled | refunded
        "gmv",               # float > 0
        "items",             # list[dict] ou coluna expandida
        "channel_source",    # str (UTM / canal de aquisição)
    ],
    "thresholds": {
        "customer_id_fill_rate": 0.60,    # mínimo 60% identificado
        "order_date_completeness": 0.99,
        "gmv_positive_rate": 0.98,
        "history_months_min": 18,
        "channel_source_fill_rate": 0.70, # para AQUIS-002 / MÍDIA-001
    }
}

ESP_EVENTS_SCHEMA = {
    "required_columns": [
        "customer_id",       # ou email para join
        "event_type",        # open | click | purchase | unsubscribe
        "event_date",        # datetime
        "campaign_id",       # str, nullable
    ],
    "thresholds": {
        "history_months_min": 12,
        "customer_id_fill_rate": 0.80,
    }
}
```

**B2B SaaS:**

```python
# shared/schemas/saas_accounts.py

ACCOUNTS_SCHEMA = {
    "required_columns": [
        "account_id",
        "account_name",
        "mrr",               # float > 0
        "plan",              # str
        "contract_start",    # date
        "renewal_date",      # date
        "status",            # active | churned | paused
        "cs_owner",          # str
    ],
    "thresholds": {
        "mrr_positive_rate": 0.99,
        "history_months_min": 12,
        "status_completeness": 0.99,
        "renewal_date_completeness": 0.90,
    }
}

PRODUCT_USAGE_SCHEMA = {
    "required_columns": [
        "account_id",        # join key
        "event_type",        # str — ações na plataforma
        "event_date",        # datetime
        "user_id",           # str, nullable
    ],
    "thresholds": {
        "account_id_fill_rate": 0.95,
        "history_months_min": 12,
    }
}
```

#### 3.2.3 Pipeline de Transformação por Task

**DIAG-001 (todos os cases):**

```
raw/orders.csv
   → [validate_schema]         → errors logged em qa/schema_errors.json
   → [standardize_columns]     → interim/orders_std.parquet
   → [compute_quality_metrics] → qa/quality_report.json
   → [generate_diag_report]    → outputs/DIAG-001-report.md + scorecard.json
```

**RETEN-001 (Pet + Moda + SaaS):**

```
interim/orders_std.parquet + interim/esp_events_std.parquet
   → [build_rfm_features]      → processed/rfm_features.parquet
   → [build_engagement_features] → processed/engagement_features.parquet
   → [merge_feature_set]       → processed/model_features.parquet
   → [train_churn_model]       → models/churn_model_v{n}.pkl + metrics.json
   → [generate_scores]         → outputs/churn_scores.csv (score file)
   → [generate_dashboard]      → outputs/dashboard_churn.{format}
   → [generate_playbook]       → outputs/win_back_playbook.md
```

**AQUIS-001 (SaaS — Lead Scoring):**

```
raw/crm_leads.csv + raw/product_usage.csv
   → [validate_schema]
   → [build_lead_features]     → processed/lead_features.parquet
   → [train_scoring_model]     → models/lead_score_v{n}.pkl
   → [generate_scores]         → outputs/lead_scores.csv
   → [generate_report]         → outputs/AQUIS-001-report.md
```

**AQUIS-002 (Pet — Cohort por Canal):**

```
interim/orders_std.parquet (com channel_source)
   → [build_cohort_table]      → processed/cohort_by_channel.parquet
   → [compute_ltv_by_channel]  → processed/ltv_channel.parquet
   → [compute_payback_by_channel]
   → [generate_cohort_dashboard] → outputs/cohort_dashboard.{format}
   → [generate_report]         → outputs/AQUIS-002-report.md
```

**EXPAN-001 (Moda — LTV + Segmentação):**

```
interim/orders_std.parquet + interim/esp_events_std.parquet
   → [compute_rfm]
   → [project_ltv_12_24m]      → processed/ltv_projected.parquet
   → [segment_customers]       → processed/segments.parquet
   → [profile_high_value]      → processed/hv_profile.parquet
   → [generate_segmentation_report] → outputs/EXPAN-001-report.md
   → [generate_score_file]     → outputs/segments_score_file.csv
```

---

### MÓDULO 3 — QA Layer (Gates de Qualidade)

**Responsabilidade:** garantir que nenhum output chegue ao cliente sem passar por validações computacionais explícitas.

#### 3.3.1 Gates por Fase

**Gate 1 — Input Validation (antes do DIAG-001)**

| Check | Método | Threshold | Ação se falhar |
|---|---|---|---|
| Schema compliance | `validate_schema()` | 0 erros críticos | BLOQUEAR — solicitar correção ao cliente |
| customer_id fill rate | `fill_rate(col)` | ≥ 60% | ALERTAR — registrar como risco |
| Histórico mínimo | `date_range()` | ≥ 18 meses | BLOQUEAR se < 12m |
| Duplicatas de order_id | `dedup_check()` | 0 duplicatas | DEDUPLICAR + registrar contagem |
| GMV negativo | `value_check()` | 0 linhas < 0 | FILTRAR + alertar |

**Gate 2 — Feature Quality (antes do treinamento)**

| Check | Threshold | Ação |
|---|---|---|
| Missing rate por feature | ≤ 20% em qualquer feature do modelo | Imputação ou drop com registro |
| Leakage check (target no conjunto de treino) | 0 colunas com correlação > 0.95 com target | BLOQUEAR — feature suspect |
| Distribuição treino vs. inferência (PSI) | PSI < 0.2 por feature | ALERTAR se > 0.2 |
| Volume mínimo de churnados | ≥ 100 eventos de churn no histórico | ALERTAR — modelo pode ser pouco confiável |

**Gate 3 — Model Performance (antes da geração do score file)**

| Métrica | Threshold mínimo | Ação se não atingir |
|---|---|---|
| AUC-ROC (churn/lead scoring) | ≥ 0.70 | BLOQUEAR — documentar limitação, escalar para decisão |
| Precision @Top20% (churn) | ≥ 0.55 | ALERTAR no relatório |
| KS Statistic | ≥ 0.25 | ALERTAR |
| Calibração (Brier Score) | ≤ 0.20 | REGISTRAR — relevante para score file |
| Lift @Decile 1 | ≥ 2.0x | ALERTAR se não atingir |

**Gate 4 — Output Completeness (antes do handoff)**

| Check | Método | Aprovação |
|---|---|---|
| Score file tem todos os campos obrigatórios | Schema check | ✅/❌ |
| Todos os clientes ativos estão no score file | Coverage check | ≥ 95% dos customer_ids ativos |
| Score file importável no ESP-alvo | Dry-run de importação | ✅/❌ |
| Dashboard renderiza sem erros | Smoke test | ✅/❌ |
| Relatório tem todas as seções definidas no spec | Section check | ✅/❌ |

#### 3.3.2 Quality Gate Report — Schema

```json
{
  "case_id": "dp-pet-001",
  "task_id": "RETEN-001",
  "gate": 3,
  "timestamp": "2026-06-25T14:30:00Z",
  "status": "PASSED",
  "checks": [
    {
      "name": "auc_roc",
      "value": 0.76,
      "threshold": 0.70,
      "passed": true
    },
    {
      "name": "precision_top20",
      "value": 0.58,
      "threshold": 0.55,
      "passed": true
    }
  ],
  "warnings": [
    "PSI > 0.15 em feature recency_days — monitorar em produção"
  ],
  "blocking_issues": [],
  "reviewer": "Cairo Cananéa",
  "decision": "APPROVED_FOR_DELIVERY"
}
```

---

### MÓDULO 4 — Output Hub (Entregáveis)

**Responsabilidade:** produzir os outputs com contrato de qualidade declarado para cada task.

#### 3.4.1 Catálogo de Outputs por Task

**DIAG-001 (todos os cases):**

| Entregável | Formato | Destinatário | Descrição |
|---|---|---|---|
| Data Readiness Report | Markdown → PDF | Cliente | Diagnóstico narrativo com seções: stack avaliado, qualidade por fonte, gaps críticos, recomendações, decisão de viabilidade |
| Data Scorecard | JSON + visualização | Cairo (interno) | Métricas objetivas por fonte — base para QA Gate 1 |
| Input Contract preenchido | Markdown | Interno | Registro do que foi recebido vs. esperado |

**RETEN-001 (Pet + Moda + SaaS):**

| Entregável | Formato | Destinatário | Descrição |
|---|---|---|---|
| Churn Score File | CSV | Cliente (ESP) | customer_id, churn_score (0–1), risk_segment (low/med/high/critical), recommended_action |
| Churn Dashboard | Looker Studio / HTML | Cliente | Visão operacional: distribuição de risco, top clientes críticos, evolução do score |
| Win-Back Playbook | Markdown → PDF | Cliente | Estratégia por segmento de risco: timing, canal, mensagem, oferta |
| Model Card | Markdown | Interno | Documentação do modelo: algoritmo, features, performance, limitações |

> **Pet:** score file inclui coluna `churn_type` (produto vs. operacional). 5 segmentos de win-back.
> **SaaS:** score file inclui `account_id`, `mrr`, `renewal_date`, `days_until_renewal`, `cs_owner`, `recommended_action`.

**AQUIS-001 (SaaS):**

| Entregável | Formato | Descrição |
|---|---|---|
| Lead Score File | CSV | lead_id, lead_score (0–1), priority_tier (hot/warm/nurture/suppress) |
| SDR Prioritization View | Dashboard | Lista ordenada por score — view diária para o time comercial |
| Scoring Report | PDF | Explicação do modelo, top features, performance, recomendações de uso |

**AQUIS-002 (Pet):**

| Entregável | Formato | Descrição |
|---|---|---|
| Cohort Dashboard | Looker Studio / HTML | LTV por canal em D30/D90/D180/D365, payback, custo de aquisição real |
| Channel Ranking | CSV + visualização | Ranking de canais por LTV, payback e qualidade do cliente adquirido |
| Budget Reallocation Memo | PDF | Recomendação de realocação com estimativa de impacto (+/- receita) |

**EXPAN-001 (Moda):**

| Entregável | Formato | Descrição |
|---|---|---|
| Segmentation Score File | CSV | customer_id, rfm_segment, ltv_12m_projected, ltv_24m_projected, value_tier |
| Segmentation Dashboard | HTML / Looker Studio | Tamanho e receita por segmento, perfil do segmento de alto valor |
| LTV Report | PDF | Metodologia, resultados, perfil do cliente de alto valor, recomendações |

#### 3.4.2 Score File — Schema Padrão (E-commerce)

```
churn_scores.csv — campos obrigatórios:

customer_id         string    — identificador único do cliente
customer_email      string    — para importação no ESP
churn_score         float     — probabilidade 0.000–1.000
risk_segment        string    — low | medium | high | critical
recommended_action  string    — texto curto, máx. 80 chars
model_version       string    — ex: "reten-001-v1.2"
score_date          date      — data de geração do score
valid_until         date      — data de validade recomendada (score_date + 30d)

# Pet adicional:
churn_type          string    — produto | operacional | unclear

# Moda adicional:
ltv_12m_projected   float     — LTV projetado em 12 meses (gerado pelo EXPAN-001)
rfm_segment         string    — champion | loyal | at_risk | lost | new
```

#### 3.4.3 Score File — Schema Padrão (B2B SaaS)

```
churn_scores_saas.csv — campos obrigatórios:

account_id              string
account_name            string
mrr                     float
plan                    string
churn_score             float     — probabilidade 0.000–1.000
risk_segment            string    — low | medium | high | critical
renewal_date            date
days_until_renewal      integer
cs_owner                string
recommended_action      string    — QBR urgente | feature adoption call | escalada AE | monitorar
model_version           string
score_date              date
```

---

### MÓDULO 5 — Feedback Loop (Aprendizado Estruturado)

**Responsabilidade:** capturar, estruturar e consolidar os aprendizados de cada case para refinamento do catálogo de tasks.

#### 3.5.1 Estrutura da Sessão de Feedback Design Partner

Cada case tem duas sessões obrigatórias de feedback (45 min cada, gravadas).

**Roteiro padronizado:**

```markdown
# Roteiro de Feedback — Design Partner
Sessão: {CASE_ID} — {TASK_ID}
Data: {DATE}
Duração: 45 min

## Bloco 1 — Processo (15 min)
1. Como foi a experiência de enviar os dados? O que foi fácil? O que deu trabalho?
2. O prazo de entrega foi compatível com sua operação? Houve pontos de ansiedade?
3. A comunicação ao longo do processo foi clara e suficiente?

## Bloco 2 — Entregável (20 min)
4. O relatório/dashboard foi compreensível sem mediação? O que ficou confuso?
5. Qual das seções do entregável foi mais valiosa? Qual foi menos?
6. Faltou algo que você esperava receber?
7. O score file foi fácil de importar no seu ESP/CRM? Algum problema técnico?

## Bloco 3 — Valor percebido (10 min)
8. Qual ação concreta você tomou (ou vai tomar) com base nos outputs?
9. Se tivesse que colocar um número: quanto vale a decisão que esta task viabilizou?
10. Você recomendaria esta task para um colega no mesmo setor? Com quais ressalvas?
```

#### 3.5.2 Learning Record — Schema

```markdown
# Learning Record — {CASE_ID} / {TASK_ID}
Data: {DATE}
Autor: Cairo Cananéa

## 1. Problemas de dados encontrados
### Não antecipados na spec:
- {problema}: {impacto} → {solução adotada} → [atualizar spec? S/N]

### Já previstos e resolvidos normalmente:
- ...

## 2. Performance do modelo
| Métrica | Valor obtido | Threshold | Delta |
|---|---|---|---|
| AUC-ROC | X.XX | 0.70 | +/-X.XX |

## 3. Desvios de prazo
| Etapa | Prazo planejado | Prazo real | Causa | Mitigação futura |
|---|---|---|---|---|

## 4. Feedback do cliente (síntese)
### Pontos positivos:
### Pontos de melhoria:
### Ação/decisão gerada:

## 5. Atualizações recomendadas ao catálogo
- [ ] Input Contract: adicionar campo {X}
- [ ] Acceptance Criteria: ajustar threshold de {Y} para {Z}
- [ ] Entregável: incluir seção {W}
- [ ] Runbook: documentar protocolo para {situação}
```

---

## 4. Plano de Execução — Roadmap do MVP

### 4.1 Fases do MVP

```
FASE 0 — Infraestrutura (Semana 1)
  Objetivo: estrutura de diretórios, schemas, scripts base

FASE 1 — Cases em paralelo: DIAG-001 (Semanas 2–3)
  Objetivo: executar DIAG-001 nos 3 cases, gerar Data Readiness Reports

FASE 2 — Tasks principais (Semanas 3–5)
  Objetivo: executar tasks analíticas em paralelo nos 3 cases

FASE 3 — QA + Handoff (Semana 5–6)
  Objetivo: quality gates, handoff sessions, score file delivery

FASE 4 — Feedback + Learnings (Semana 6)
  Objetivo: sessões de feedback Design Partner, learning records, atualização do catálogo
```

### 4.2 Cronograma Detalhado

| Semana | Atividade | Case | Output |
|---|---|---|---|
| S1 — D0–D5 | Setup de infraestrutura | Todos | Estrutura de diretórios, schemas declarados, scripts de validação |
| S1 — D0–D5 | Onboarding + coleta de inputs | Pet + Moda + SaaS | input-contract.md preenchido por case |
| S2 — D6–D10 | Execução DIAG-001 (Pet) | Pet | Data Readiness Report Pet |
| S2 — D6–D10 | Execução DIAG-001 (Moda) | Moda | Data Readiness Report Moda |
| S2 — D6–D10 | Execução DIAG-001 (SaaS) | SaaS | Data Readiness Report SaaS |
| S2 — D10 | Entrega DIAG-001 (3 cases) | Todos | 3 relatórios + 3 scorecards |
| S3 — D11–D15 | Feature engineering: Pet (RETEN + AQUIS-002) | Pet | processed/rfm + cohort features |
| S3 — D11–D15 | Feature engineering: Moda (RETEN + EXPAN) | Moda | processed/rfm + ltv features |
| S3 — D11–D15 | Feature engineering: SaaS (AQUIS + RETEN) | SaaS | processed/lead + account features |
| S4 — D16–D20 | Treinamento + QA Gate 2+3: Pet | Pet | Modelos + quality gate reports |
| S4 — D16–D20 | Treinamento + QA Gate 2+3: Moda | Moda | Modelos + quality gate reports |
| S4 — D16–D20 | Treinamento + QA Gate 2+3: SaaS | SaaS | Modelos + quality gate reports |
| S5 — D21–D25 | Geração de outputs + QA Gate 4: Pet | Pet | Score files + dashboards + playbooks |
| S5 — D21–D25 | Geração de outputs + QA Gate 4: Moda | Moda | Score files + dashboards + reports |
| S5 — D21–D25 | Geração de outputs + QA Gate 4: SaaS | SaaS | Score files + dashboards + reports |
| S6 — D26–D30 | Handoff sessions (3 cases × 75 min) | Todos | Handoff gravado, perguntas respondidas |
| S6 — D28–D30 | Sessões de feedback Design Partner | Todos | 3 feedback sessions gravadas |
| S6 — D30 | Learning Records + atualização do catálogo | Cairo | learnings.md + spec updates |

### 4.3 Dependências Críticas

```
D0 → Inputs do cliente recebidos em D2 (BLOQUEANTE)
DIAG-001 entregue → liberação do pagamento etapa 2 (FINANCEIRO)
DIAG-001 aprovado → início das tasks principais (TÉCNICO)
QA Gates 2+3 passando → geração de outputs (QUALIDADE)
QA Gate 4 passando → handoff autorizado (QUALIDADE)
Handoff realizado → cobrança do pagamento etapa 3 (FINANCEIRO)
```

---

## 5. Integrações Técnicas

### 5.1 Fontes de Dados por Case

**DP-PET-001:**

| Fonte | Tipo | Protocolo de extração | Formato recebido |
|---|---|---|---|
| VTEX (pedidos) | API ou export manual | Export CSV do painel admin | CSV |
| Klaviyo (ESP events) | Export manual | Activity export por período | CSV |
| GA4 | BigQuery export ou CSV | BQ → CSV ou export manual | CSV |
| Sistema de assinatura | Manual | Export CSV do sistema | CSV |

**DP-MODA-001:** idêntico ao Pet, sem sistema de assinatura obrigatório.

**DP-SAAS-001:**

| Fonte | Tipo | Protocolo | Formato |
|---|---|---|---|
| HubSpot / Salesforce | Export manual ou API | Export CSV de contacts/deals | CSV |
| Mixpanel / Amplitude | Export manual | Data export por account | CSV / JSON |
| Stripe / RecorrePay | Export manual | Revenue report export | CSV |
| Intercom / Zendesk | Export manual | Ticket export | CSV |

### 5.2 Outputs → Integrações de Destino

| Output | Destino | Protocolo de entrega |
|---|---|---|
| Churn score file (Pet/Moda) | Klaviyo | Import manual CSV → Custom Property |
| Churn score file (Pet/Moda) | RD Station | Import de lista com propriedades customizadas |
| Lead score file (SaaS) | HubSpot | Import CSV → Custom Contact Property |
| Lead score file (SaaS) | Salesforce | Data Loader / Import Wizard |
| Dashboards | Looker Studio / Metabase | Link compartilhado com permissão view-only |
| Relatórios | PDF entregue por e-mail / Google Drive shared folder | — |

### 5.3 Stack Técnica do MVP

```
Linguagem principal:   Python 3.11+
Manipulação de dados:  pandas, polars (para datasets grandes)
ML:                    scikit-learn (baseline), lightgbm (modelos finais)
Feature engineering:   pandas, feature-engine
Serialização:          joblib (modelos), parquet (datasets processados)
Validação de schema:   pandera
Visualizações:         plotly (HTML interativo), matplotlib (PDFs)
Dashboards:            Looker Studio (link compartilhado) ou HTML self-contained
Relatórios:            Markdown → pandoc → PDF
Versionamento:         Git (sem dados sensíveis — raw/ gitignored)
Secrets:               .env local (nunca commitado)
```

---

## 6. Controles de Qualidade

### 6.1 QA por Camada

```
CAMADA DE DADOS
  ├── Schema validation (pandera) — roda no ingest, antes de qualquer transformação
  ├── Range checks — datas futuras, valores negativos, IDs nulos em campos obrigatórios
  ├── Referential integrity — todo order_id referenciado no ESP existe nos pedidos
  └── Temporal consistency — sem pedidos com data_entrega < data_pedido

CAMADA DE FEATURES
  ├── Missing rate por feature — máximo 20% aceitável
  ├── Infinite / NaN check — zero infinitos ou NaN no dataset final
  ├── Leakage check — correlação entre features e target
  └── Distribution check — PSI entre treino e base de inferência

CAMADA DE MODELO
  ├── Performance gates (ver §3.3.1 Gate 3)
  ├── Reproducibility check — seed fixo, output idêntico em re-runs
  ├── Calibration check — scores refletem probabilidades reais
  └── Feature importance audit — top 3 features têm explicação de negócio

CAMADA DE OUTPUT
  ├── Schema compliance do score file
  ├── Coverage check — % de clientes ativos no score file
  ├── Score distribution — nenhum score file com > 80% em um único segmento
  ├── ESP import dry-run — validar antes de entregar ao cliente
  └── Dashboard smoke test — renderização sem erros em browser padrão
```

### 6.2 Checklist de Handoff

Antes de qualquer sessão de handoff com o cliente:

```
PRÉ-HANDOFF CHECKLIST — {CASE_ID} / {TASK_ID}

Dados e modelo:
[ ] QA Gate 3 passou com status APPROVED_FOR_DELIVERY
[ ] Model card preenchido e revisado
[ ] Reprodutibilidade verificada (re-run produz mesmo output)

Score file:
[ ] QA Gate 4 passou
[ ] Formato testado no ESP/CRM alvo
[ ] Campos obrigatórios presentes e preenchidos
[ ] Cobertura ≥ 95% dos clientes ativos

Relatório e dashboard:
[ ] Todas as seções do spec presentes
[ ] Dashboard renderiza sem erros
[ ] Números no relatório batem com o score file
[ ] Linguagem acessível para o perfil do decisor

Logística:
[ ] Entregáveis em pasta Google Drive compartilhada com o cliente
[ ] Agenda de handoff confirmada (75 min)
[ ] Handoff gravado (com consentimento)
[ ] Script de handoff preparado (narrative + Q&A esperado)
[ ] Próximos passos definidos para comunicar ao cliente
```

### 6.3 Acceptance Criteria por Task

**DIAG-001 — Aceito quando:**
- Relatório cobre 100% das fontes de dados declaradas no onboarding
- Scorecard de qualidade tem avaliação explícita (OK / RISCO / BLOQUEIO) para cada fonte
- Decisão de viabilidade é binária e justificada (APROVADO / BLOQUEADO + motivo)
- Nenhuma seção tem "a definir" ou "verificar depois"

**RETEN-001 — Aceito quando:**
- AUC-ROC ≥ 0.70 no conjunto de teste
- Score file cobre ≥ 95% dos clientes ativos
- Score file importa no ESP sem erros
- Dashboard exibe top 50 clientes de maior risco com ação recomendada
- Playbook de win-back tem estratégia distinta para ≥ 3 segmentos

**AQUIS-001 — Aceito quando:**
- AUC-ROC ≥ 0.70 no conjunto de teste
- Score file cobre 100% dos leads ativos no CRM
- Priority tier (hot/warm/nurture/suppress) atribuído a todos os leads
- Score file importa no HubSpot / Salesforce sem erros

**AQUIS-002 — Aceito quando:**
- Análise cobre ≥ 3 canais de aquisição com volume suficiente
- LTV calculado em D30, D90, D180, D365 por canal
- Payback calculado para cada canal com budget investido real
- Recomendação de realocação de budget tem estimativa de impacto (R$)

**EXPAN-001 — Aceito quando:**
- Segmentação cobre ≥ 5 segmentos RFM nomeados
- LTV projetado em 12 e 24 meses com metodologia declarada
- Perfil do cliente de alto valor inclui canal de aquisição, categoria e comportamento de e-mail
- Score file importa no ESP sem erros

---

## 7. Riscos e Mitigações

| Risco | Probabilidade | Impacto | Mitigação |
|---|---|---|---|
| Dados do cliente chegam com qualidade abaixo do mínimo | Média | Alto | DIAG-001 identifica antes do investimento principal; contrato prevê saída neste ponto |
| Guest checkout > 40% inviabiliza modelagem individual | Média (pet/moda) | Alto | Fallback: modelagem por coorte de e-mail em vez de customer_id |
| AUC-ROC abaixo do threshold | Baixa-Média | Médio | Documentar limitação no model card; oferecer re-treinamento com features adicionais |
| Cliente não entrega inputs no prazo | Média | Médio | Contrato define D2 como prazo; atraso do cliente suspende contagem de prazo da Conectivo |
| ESP do cliente não aceita o formato do score file | Baixa | Médio | Dry-run no QA Gate 4 antes do handoff; fallback: entrega como planilha com instruções de import manual |
| Dados do SaaS sem separação account/contact | Média (SaaS) | Alto | Campo verificado explicitamente no DIAG-001 — bloqueante para RETEN-001 se ausente |
| Dados de produto (Mixpanel) com account_id inconsistente | Alta (SaaS) | Alto | ETL de reconciliação de IDs incluído como etapa padrão; tempo estimado: +1–2 dias |
| Escopo change solicitado durante execução | Baixa | Médio | Protocolo de aditivo: qualquer mudança de escopo é documentada, precificada e aprovada antes de executar |

---

## 8. Definições de Sucesso do MVP

### 8.1 Critérios de Sucesso Operacional

```
✅ 3 cases completados dentro do prazo contratado (20 dias úteis cada)
✅ 0 retrabalhos de entregável por falha de QA após handoff
✅ 3 sessões de feedback realizadas com gravação e transcrição
✅ 3 learning records preenchidos e revisados
✅ 100% dos pagamentos recebidos conforme cronograma
```

### 8.2 Critérios de Sucesso de Produto

```
✅ ≥ 5 atualizações identificadas para o catálogo de tasks (specs, runbook, schemas)
✅ ≥ 1 benchmark de performance de modelo documentado por task type
✅ ≥ 1 protocolo de edge case documentado por case (ex.: guest checkout, ID mismatch)
✅ 3 case studies anônimos estruturados e aprovados pelos clientes
✅ ≥ 1 indicação ou interesse em task adicional gerado pelos Design Partners
```

### 8.3 Métricas de Aprendizado

| Métrica | Como medir | Meta MVP |
|---|---|---|
| NPS de processo (pós-feedback) | Pergunta direta na sessão (0–10) | ≥ 8 em todos os cases |
| Tempo real de execução por task | Registro no tracker | Documentado para calibrar estimativas futuras |
| % de campos do input-contract preenchidos corretamente na 1ª tentativa | Contagem no QA Gate 1 | Documentado — baseline para v2 do onboarding |
| Número de re-entregas solicitadas pelo cliente | Registro | 0 — meta de qualidade |

---

## 9. Próximas Versões (Pós-MVP)

Este MVP gera o fundamento para iterações futuras do sistema:

**MVP+1 — Automação de ingestão:**
Substituir exports manuais por conectores diretos (VTEX API, Klaviyo API, HubSpot API) para reduzir o tempo de setup de D2 para horas.

**MVP+2 — Score file autopublish:**
Pipeline que publica o score file diretamente no ESP/CRM via API — eliminando o step manual de import do cliente.

**MVP+3 — Dashboard self-service:**
Transformar os outputs de dashboard em uma interface web que o cliente acessa diretamente, sem depender de Looker Studio ou HTML estático.

**MVP+4 — Agente de monitoramento (IA-001):**
Extensão natural do RETEN-001 — score de churn recalculado automaticamente em frequência semanal, com alertas proativos. Produto de retainer recorrente.

---

## 10. Glossário Técnico

| Termo | Definição |
|---|---|
| Task | Unidade de entrega do catálogo TaaS — escopo fechado, prazo garantido, acceptance criteria assinados |
| Case | Instância de um conjunto de tasks contratadas por um cliente específico |
| Input Contract | Documento que especifica os inputs esperados vs. recebidos, com checklist de qualidade |
| Score File | CSV estruturado com identificador do cliente, score preditivo e metadados — pronto para importar no ESP/CRM |
| Quality Gate | Conjunto de verificações computacionais que um artefato deve passar antes de avançar na pipeline |
| Model Card | Documentação padronizada de um modelo de ML: algoritmo, features, performance, limitações, data de validade |
| Handoff | Sessão de entrega ao cliente (75 min) — demonstração dos outputs, walkthrough de uso, Q&A |
| Design Partner | Cliente que aceita desconto de 30% em troca de feedback estruturado e autorização de case anônimo |
| AUC-ROC | Area Under the ROC Curve — métrica principal de discriminação para modelos de classificação binária |
| PSI | Population Stability Index — mede drift de distribuição entre treino e inferência |
| RFM | Recência, Frequência, Monetário — framework de segmentação de clientes por comportamento de compra |
| LTV | Lifetime Value — valor total que um cliente gera ao longo de sua relação com a empresa |
| Churn | Abandono ou cancelamento — em e-commerce, parada de recompras; em SaaS, não renovação de contrato |
| Win-Back | Estratégia de reativação de clientes inativos ou em risco de churn |

---

*Documento gerado em: 2026-05-28*
*Próxima revisão recomendada: após conclusão do primeiro case (DP-PET-001 ou DP-MODA-001)*
*Versão 1.0.0 — draft para aprovação*
