# Spec — Dados Sintéticos para Demo dos Mini-Cases Design Partner
**Conectivo TaaS · Versão de Demonstração**

```
ID:           SYNTH-SPEC-001
Versão:       1.0.0
Status:       Draft
Data:         2026-05-28
Depende de:   MVP-SPEC-001 (design do sistema)
Propósito:    Geração de dados sintéticos realistas para rodar os 3 cases
              internamente, sem exposição de dados reais de clientes
```

---

## 0. Por que dados sintéticos — e o que "realista" significa aqui

Dados puramente aleatórios não servem. Um gerador que sorteia RFM uniformemente
nunca produz o padrão de Pareto (20% dos clientes = 80% da receita) — e o modelo
de churn não vai encontrar sinal onde não há estrutura.

**Realista significa:**
1. As distribuições refletem o comportamento real da vertical (ciclo de pet ≠ ciclo de moda)
2. Os dados têm os problemas certos: guest checkout, UTM faltando, duplicatas — para
   o DIAG-001 ter algo para encontrar
3. Os clientes têm trajetórias coerentes: quem tem RFM alto não tem score de churn alto
4. Os modelos treinados nesses dados produzem métricas plausíveis (AUC 0.72–0.80),
   não perfeitas (AUC 0.99 = dado viciado)

---

## 1. Estrutura Geral dos Geradores

Cada vertical tem um módulo gerador independente:

```
synthetic/
├── generators/
│   ├── pet_generator.py       # DP-PET-001
│   ├── moda_generator.py      # DP-MODA-001
│   └── saas_generator.py      # DP-SAAS-001
│
├── config/
│   ├── pet_params.yaml        # parâmetros configuráveis por vertical
│   ├── moda_params.yaml
│   └── saas_params.yaml
│
├── validators/
│   └── validate_synthetic.py  # roda os mesmos schema guards do MVP real
│
├── profiles/
│   ├── pet_customer_profiles.yaml   # arquétipos de clientes por segmento
│   ├── moda_customer_profiles.yaml
│   └── saas_account_profiles.yaml
│
└── run_all.py                 # gera os 3 datasets com um único comando
```

**Interface de uso:**

```bash
# Gera todos os cases com semente fixa (reprodutível)
python synthetic/run_all.py --seed 42 --output-dir cases/

# Gera apenas um case
python synthetic/generators/pet_generator.py \
  --config synthetic/config/pet_params.yaml \
  --seed 42 \
  --output cases/dp-pet-001/data/raw/

# Regenera com parâmetros customizados (para demonstração ao vivo)
python synthetic/generators/pet_generator.py \
  --churn-rate 0.22 \
  --n-customers 3000 \
  --seed 99
```

---

## 2. Parâmetros Globais dos Geradores

Parâmetros comuns a todos os geradores, definidos em `config/global_params.yaml`:

```yaml
# Reprodutibilidade
random_seed: 42
faker_locale: pt_BR        # nomes, cidades, emails em português

# Período de dados
history_start: "2023-11-01"
history_end:   "2026-05-01"  # ~18 meses de histórico
snapshot_date: "2026-05-01"  # data de referência para calcular RFM

# Problemas de dados introduzidos (para o DIAG-001 ter algo real para reportar)
data_quality_issues:
  guest_checkout_rate: 0.28          # 28% dos pedidos sem customer_id
  utm_missing_rate: 0.22             # 22% dos pedidos sem canal de origem
  email_duplicate_rate: 0.03         # 3% de duplicatas de e-mail
  order_date_future_rate: 0.005      # 0.5% de datas no futuro (erro de sistema)
  negative_gmv_rate: 0.008           # 0.8% de linhas negativas (estornos mal registrados)

# Escala — ajustável por apresentação
n_customers_default: 5000
n_orders_per_active_customer: 8.5    # média de pedidos por cliente ativo
```

---

## 3. Gerador Pet (`pet_generator.py`)

### 3.1 Parâmetros da Vertical

```yaml
# config/pet_params.yaml

vertical: pet
case_id: dp-pet-001

# Perfil de receita
gmv_annual_range: [8_000_000, 22_000_000]    # R$ 8M–22M GMV anual
avg_order_value: { mean: 185, std: 62 }       # ticket médio R$ 185
avg_orders_per_customer_per_year: 9.2         # ciclo curto de recompra

# Ciclo de recompra (calibrado para pet)
reorder_cycle_days:
  food:       { mean: 22, std: 5 }      # ração: ciclo ~22 dias
  hygiene:    { mean: 45, std: 12 }     # higiene: ciclo ~45 dias
  treats:     { mean: 30, std: 8 }      # petiscos: ciclo ~30 dias
  medicine:   { mean: 60, std: 15 }     # medicamentos: ciclo ~60 dias

# Categorias de produto com proporção
product_categories:
  food:       0.48
  hygiene:    0.18
  treats:     0.21
  medicine:   0.13

# Churn
churn_window_days: 55       # janela de churn calibrada para pet (ciclo curto)
churn_rate_overall: 0.19    # 19% de taxa de churn — patamar realista para pet recorrente
churn_types:
  product:    0.45           # trocou de marca/produto
  operational: 0.40          # fricção na assinatura, esquecimento
  unclear:    0.15           # sinal misto

# Clube de assinatura
subscription_club:
  enabled: true
  subscriber_rate: 0.31      # 31% dos clientes são assinantes
  churn_rate_subscribers: 0.09   # assinantes têm churn 2x menor
  churn_rate_non_subscribers: 0.24

# Canais de aquisição (para AQUIS-002)
acquisition_channels:
  google_search:   0.28
  meta:            0.22
  tiktok:          0.14
  email:           0.11
  organic:         0.09
  influencer:      0.08
  referral:        0.05
  other:           0.03

# LTV real por canal (heterogeneidade proposital — para o cohort analysis descobrir)
ltv_multiplier_by_channel:
  referral:        1.45   # melhor canal em LTV — não o mais barato
  email:           1.32
  organic:         1.28
  google_search:   1.00
  meta:            0.91
  tiktok:          0.72   # alto volume, LTV baixo — insight para o cliente
  influencer:      0.85
  other:           0.90
```

### 3.2 Arquétipos de Clientes

```yaml
# profiles/pet_customer_profiles.yaml
# 6 arquétipos que determinam trajetórias de compra coerentes

profiles:
  - name: tutor_fiel
    weight: 0.22          # 22% da base
    description: "Compra ração todo mês há 2+ anos. Clube ativo."
    rfm:
      recency_days: { mean: 18, std: 6 }
      frequency_orders: { mean: 24, std: 5 }   # último 2 anos
      monetary_ltv: { mean: 4200, std: 900 }
    churn_prob: 0.04
    churn_type_if_churn: operational     # se sair, é por atrito

  - name: comprador_ocasional
    weight: 0.31
    description: "Compra 3–5x por ano, principalmente petiscos e higiene."
    rfm:
      recency_days: { mean: 55, std: 20 }
      frequency_orders: { mean: 6, std: 2 }
      monetary_ltv: { mean: 950, std: 300 }
    churn_prob: 0.18
    churn_type_if_churn: product

  - name: novo_cliente
    weight: 0.18
    description: "Primeira compra nos últimos 90 dias. Ainda sem padrão."
    rfm:
      recency_days: { mean: 30, std: 20 }
      frequency_orders: { mean: 1.5, std: 0.5 }
      monetary_ltv: { mean: 280, std: 120 }
    churn_prob: 0.35      # alto — ainda não formou hábito
    churn_type_if_churn: unclear

  - name: risco_alto
    weight: 0.14
    description: "Comprava regularmente, frequência caiu nos últimos 60 dias."
    rfm:
      recency_days: { mean: 70, std: 15 }
      frequency_orders: { mean: 10, std: 3 }    # histórico alto
      monetary_ltv: { mean: 1800, std: 600 }
    churn_prob: 0.68      # alta prob — target do RETEN-001
    churn_type_if_churn: product    # 60% produto, 40% operacional

  - name: inativo_reativavel
    weight: 0.09
    description: "Sem compra há 120–180 dias. LTV histórico alto."
    rfm:
      recency_days: { mean: 150, std: 20 }
      frequency_orders: { mean: 14, std: 4 }
      monetary_ltv: { mean: 2600, std: 800 }
    churn_prob: 0.82
    churn_type_if_churn: operational   # prime target para win-back

  - name: churned
    weight: 0.06
    description: "Sem compra há 180+ dias. Considera-se churned."
    rfm:
      recency_days: { mean: 220, std: 40 }
      frequency_orders: { mean: 5, std: 2 }
      monetary_ltv: { mean: 700, std: 350 }
    churn_prob: 0.97
    churn_type_if_churn: product
```

### 3.3 Tabelas Geradas

**`orders.csv`** (~42.500 linhas para 5.000 clientes):

| Coluna | Tipo | Distribuição / Lógica |
|---|---|---|
| `order_id` | str | UUID4 — único |
| `customer_id` | str nullable | NULL em 28% das linhas (guest checkout) |
| `customer_email` | str | Faker pt_BR — único por cliente |
| `order_date` | datetime | Distribuído no período com sazonalidade pet |
| `order_status` | str | 94% completed, 4% cancelled, 2% refunded |
| `gmv` | float | LogNormal(mean=185, std=62) — ticket médio realista |
| `product_category` | str | food/hygiene/treats/medicine |
| `channel_source` | str nullable | NULL em 22%; resto por distribuição de canais |
| `is_subscription` | bool | True em 31% dos pedidos de assinantes |
| `utm_source` | str nullable | Detalhe de UTM onde disponível |

**`esp_events.csv`** (~85.000 linhas):

| Coluna | Tipo | Lógica |
|---|---|---|
| `customer_id` | str | Join com orders |
| `customer_email` | str | |
| `event_type` | str | open, click, purchase_trigger, unsubscribe |
| `event_date` | datetime | Correlacionado com padrão de compra do cliente |
| `campaign_id` | str nullable | |
| `engagement_score` | float | Derivado de opens + clicks (para features do modelo) |

**`subscriptions.csv`** (~1.550 linhas — assinantes):

| Coluna | Tipo | |
|---|---|---|
| `customer_id` | str | |
| `subscription_status` | str | active, paused, cancelled |
| `start_date` | date | |
| `cancellation_date` | date nullable | Preenchido se cancelled |
| `cancellation_reason` | str nullable | product_change, price, forgot, other |
| `product_category` | str | Categoria principal da assinatura |

---

## 4. Gerador Moda (`moda_generator.py`)

### 4.1 Parâmetros da Vertical

```yaml
# config/moda_params.yaml

vertical: moda
case_id: dp-moda-001

gmv_annual_range: [12_000_000, 35_000_000]
avg_order_value: { mean: 310, std: 95 }       # ticket maior — moda premium
avg_orders_per_customer_per_year: 4.8         # ciclo mais longo que pet

# Ciclo de recompra (moda tem forte sazonalidade)
reorder_cycle_days:
  basics:      { mean: 60, std: 20 }    # básicos: compra trimestral
  seasonal:    { mean: 90, std: 25 }    # sazonais: compra sazonal
  premium:     { mean: 120, std: 30 }   # premium: compra eventual

# Sazonalidade intensa (diferente do pet)
seasonality:
  january:  0.45    # liquidação — pico muito alto
  february: 0.65
  march:    0.80
  april:    0.72
  may:      0.78
  june:     0.55    # inverno — compra mais fraca
  july:     0.52
  august:   0.60
  september: 0.70
  october:  0.82
  november: 1.40    # Black Friday — pico máximo
  december: 1.20    # Natal

# Churn window mais longa (ciclo longo)
churn_window_days: 120    # cliente sem compra em 120d é candidato a churn
churn_rate_overall: 0.24  # moda tem churn maior — menor necessidade recorrente

# Canais de aquisição
acquisition_channels:
  instagram:       0.31   # moda é fortemente visual — IG domina
  google_shopping: 0.22
  tiktok:          0.18
  email:           0.12
  organic:         0.09
  influencer:      0.05
  other:           0.03

ltv_multiplier_by_channel:
  email:           1.38   # email traz cliente fiel
  organic:         1.25
  google_shopping: 1.10
  instagram:       1.00
  influencer:      0.88
  tiktok:          0.75   # mais volume, menos LTV — típico de moda rápida

# Segmentos RFM com peso realista (distribuição de Pareto)
segments:
  champion:    { weight: 0.08, ltv_multiplier: 4.2 }
  loyal:       { weight: 0.16, ltv_multiplier: 2.8 }
  potential:   { weight: 0.22, ltv_multiplier: 1.6 }
  new:         { weight: 0.19, ltv_multiplier: 0.8 }
  at_risk:     { weight: 0.18, ltv_multiplier: 1.2 }
  hibernating: { weight: 0.11, ltv_multiplier: 0.5 }
  lost:        { weight: 0.06, ltv_multiplier: 0.2 }
```

### 4.2 Tabelas Geradas

**`orders.csv`** (~24.000 linhas):

Mesma estrutura do Pet, com adições:

| Coluna extra | Tipo | Lógica |
|---|---|---|
| `product_category` | str | basics/seasonal/premium (3 categorias de moda) |
| `first_purchase_category` | str | Categoria de entrada do cliente (feature para EXPAN-001) |
| `discount_applied` | bool | True em 35% dos pedidos (impacto no LTV) |
| `discount_pct` | float nullable | % de desconto quando aplicado |

---

## 5. Gerador SaaS (`saas_generator.py`)

### 5.1 Parâmetros da Vertical

```yaml
# config/saas_params.yaml

vertical: saas
case_id: dp-saas-001

arr_range: [3_500_000, 14_000_000]    # ARR R$ 3.5M–14M
n_accounts: 280                         # base de contas (SMB + Mid-Market)
avg_mrr_per_account: { mean: 4200, std: 2800 }
contract_duration_months: { mean: 14, std: 6 }

# Segmentação de contas
account_segments:
  smb:        { weight: 0.62, mrr_range: [800, 3500] }
  mid_market: { weight: 0.30, mrr_range: [3500, 12000] }
  enterprise: { weight: 0.08, mrr_range: [12000, 35000] }

# Churn de contrato
churn_rate_annual:
  smb:        0.26    # SMB churn mais alto
  mid_market: 0.15
  enterprise: 0.07

# Sinais de saúde do produto (para features do RETEN-001)
product_health_signals:
  login_frequency:    { healthy_days_per_week: 4.5, churning_days_per_week: 1.2 }
  feature_adoption:   { healthy_features_used: 7, churning_features_used: 2 }
  support_tickets:    { healthy_per_month: 0.8, churning_per_month: 2.4 }

# CRM (para AQUIS-001 Lead Scoring)
leads:
  n_total_leads: 1800
  conversion_rate: 0.12           # 12% de taxa de conversão lead → cliente
  avg_deal_cycle_days: 52         # ciclo médio de 52 dias
  conversion_signals:             # features com sinal real para o modelo
    demo_requested:     2.8       # multiplica probabilidade de conversão
    free_trial_active:  2.1
    pricing_page_visits: 1.7      # ≥ 3 visitas = forte sinal
    email_clicks_3d:    1.5
    company_size_fit:   1.4       # porte dentro do ICP

# Lead sources (para análise de qualidade por origem)
lead_sources:
  inbound_seo:     { weight: 0.28, conversion_mult: 1.35 }
  linkedin_ads:    { weight: 0.22, conversion_mult: 1.10 }
  cold_outbound:   { weight: 0.19, conversion_mult: 0.65 }
  referral:        { weight: 0.14, conversion_mult: 1.80 }
  webinar:         { weight: 0.10, conversion_mult: 1.45 }
  other:           { weight: 0.07, conversion_mult: 0.90 }
```

### 5.2 Tabelas Geradas

**`accounts.csv`** (280 linhas):

| Coluna | Tipo | |
|---|---|---|
| `account_id` | str | UUID4 |
| `account_name` | str | Faker — empresa fictícia PT-BR |
| `mrr` | float | Por segmento |
| `plan` | str | starter/growth/professional/enterprise |
| `contract_start` | date | |
| `renewal_date` | date | |
| `status` | str | active/churned/paused |
| `cs_owner` | str | Um de 5 nomes fictícios de CS |
| `account_segment` | str | smb/mid_market/enterprise |

**`product_usage.csv`** (~38.000 linhas):

| Coluna | Tipo | Lógica |
|---|---|---|
| `account_id` | str | Join com accounts |
| `event_date` | date | Diário — últimos 12 meses |
| `login_count` | int | Por conta por dia |
| `features_used` | int | Número de features distintas ativadas no dia |
| `session_duration_min` | float | Duração média de sessão |
| `support_tickets_opened` | int | Tickets no dia (0 ou 1 na maioria) |
| `api_calls` | int | Chamadas de API (proxy de integração) |

> Os valores de `product_usage` são correlacionados com o risco de churn
> declarado na conta: contas `status=churned` têm declínio gradual de uso
> nos 90 dias antes do cancelamento — esse é o sinal que o RETEN-001 vai capturar.

**`leads.csv`** (1.800 linhas — para AQUIS-001):

| Coluna | Tipo | |
|---|---|---|
| `lead_id` | str | |
| `company_name` | str | |
| `contact_name` | str | |
| `contact_title` | str | CMO, Head of Growth, VP Sales, etc. |
| `company_size` | str | 1-10 / 11-50 / 51-200 / 201-500 |
| `vertical` | str | Setor da empresa |
| `lead_source` | str | |
| `created_date` | date | |
| `demo_requested` | bool | |
| `free_trial_active` | bool | |
| `pricing_page_visits` | int | |
| `email_clicks_3d` | int | |
| `converted` | bool | Target do modelo — 12% de positivos |
| `conversion_date` | date nullable | |
| `days_to_conversion` | int nullable | |

---

## 6. Injeção Controlada de Problemas de Dados

O DIAG-001 precisa ter algo real para encontrar. Cada gerador injeta problemas
específicos da vertical, com intensidade configurável:

```yaml
# Problemas injetados por vertical

pet:
  guest_checkout_rate: 0.28          # acima do threshold de 40%? Não — não bloqueia, mas aparece no relatório
  utm_missing_rate: 0.22             # abaixo de 70% de preenchimento = risco para AQUIS-002
  esp_customer_id_mismatch: 0.08     # 8% dos eventos de e-mail sem match no pedido
  subscription_status_inconsistency: 0.04  # 4% de assinantes com status conflitante

moda:
  guest_checkout_rate: 0.33          # moda tende a ter mais guest — risco moderado
  utm_missing_rate: 0.31             # maior gap de UTM — afeta mais o AQUIS-002
  duplicate_orders: 0.02             # 2% de pedidos duplicados (erro de integração)
  discount_flag_missing: 0.15        # 15% sem flag de desconto — afeta EXPAN-001

saas:
  mrr_crm_financial_mismatch: 0.11   # 11% das contas com MRR diferente entre CRM e Stripe
  account_contact_not_linked: 0.09   # 9% dos leads sem account_id (problema estrutural de CRM)
  renewal_date_missing: 0.07         # 7% sem renewal_date — risco para RETEN-001
  product_usage_gap_days: 14         # gap de 14 dias sem dados de uso (outage simulado)
```

**Os problemas são documentados no `qa/injected_issues.json`** de cada case —
para que o avaliador possa verificar se o DIAG-001 os encontrou todos.

```json
{
  "case_id": "dp-pet-001",
  "injected_issues": [
    {
      "id": "pet-issue-001",
      "type": "guest_checkout",
      "description": "28% dos pedidos sem customer_id",
      "expected_finding": "DIAG-001 deve reportar fill_rate de customer_id como 72% e classificar como RISCO",
      "severity": "medium"
    },
    {
      "id": "pet-issue-002",
      "type": "utm_missing",
      "description": "22% dos pedidos sem channel_source",
      "expected_finding": "DIAG-001 deve alertar que análise de cohort (AQUIS-002) terá cobertura reduzida",
      "severity": "medium"
    }
  ]
}
```

---

## 7. Validação dos Dados Sintéticos

Antes de alimentar o pipeline do MVP, os dados sintéticos passam pelos mesmos
schema guards do sistema real:

```python
# synthetic/validators/validate_synthetic.py

def validate_synthetic_dataset(case_id: str, df_orders: pd.DataFrame) -> dict:
    """
    Roda os mesmos checks do QA Gate 1 nos dados sintéticos.
    Retorna report com checks passados e alertas esperados.
    """
    checks = []

    # Check 1: schema compliance
    schema = get_schema_for_case(case_id)
    errors = schema.validate(df_orders, lazy=True)
    checks.append({"name": "schema_compliance", "passed": len(errors) == 0})

    # Check 2: customer_id fill rate
    fill_rate = df_orders["customer_id"].notna().mean()
    checks.append({
        "name": "customer_id_fill_rate",
        "value": round(fill_rate, 3),
        "threshold": 0.60,
        "passed": fill_rate >= 0.60,
        "expected": True   # deve passar — não queremos bloquear o case demo
    })

    # Check 3: date range
    months = (df_orders["order_date"].max() - df_orders["order_date"].min()).days / 30
    checks.append({
        "name": "history_months",
        "value": round(months, 1),
        "threshold": 18,
        "passed": months >= 18
    })

    return {
        "case_id": case_id,
        "dataset": "orders",
        "timestamp": datetime.now().isoformat(),
        "all_passed": all(c["passed"] for c in checks),
        "checks": checks
    }
```

**Critério de aceitação dos dados sintéticos:**
- Todos os QA Gates 1 passam (exceto os problemas injetados intencionalmente)
- Os problemas injetados aparecem com as métricas corretas no relatório de validação
- Nenhum dado sintético escapa dos ranges definidos nos parâmetros (ex.: GMV negativo não-intencional)

---

## 8. Verificações de Realismo Estatístico

Após a geração, um notebook de verificação confirma que os dados têm as
propriedades estatísticas esperadas:

```
notebooks/verify_synthetic_realism.ipynb

Checks por vertical:

PET:
  ✅ Distribuição de GMV por pedido segue LogNormal (skew positivo)
  ✅ Ciclo médio de recompra de ração: 22 ± 5 dias
  ✅ Taxa de churn geral: 19% ± 2%
  ✅ Distribuição de churn type: 45% produto / 40% operacional / 15% unclear
  ✅ Pareto: top 20% clientes = 68-72% da receita
  ✅ AUC do modelo de churn em holdout: entre 0.70 e 0.82 (não perfeito)

MODA:
  ✅ Sazonalidade: novembro 1.4x a média, julho 0.52x
  ✅ Ticket médio de R$ 310 ± 95 — distribuição correta
  ✅ Segmentos RFM com proporções definidas (champions = 8% dos clientes)
  ✅ LTV de champions ≥ 4x LTV de clientes at_risk
  ✅ Taxa de churn: 24% ± 2%

SAAS:
  ✅ Conversão de leads: 12% ± 1.5%
  ✅ Correlação entre product usage decline e churn: r > 0.55
  ✅ MRR total coerente com ARR declarado
  ✅ Distribuição de account segments: 62% SMB / 30% MM / 8% Enterprise
  ✅ AUC do lead scoring em holdout: entre 0.71 e 0.80
```

---

## 9. Seed de Demonstração vs. Seed de Desenvolvimento

Dois modos de operação:

| Modo | Seed | Propósito | Características |
|---|---|---|---|
| **Demo** | `seed=42` | Apresentações, handoffs | Dados com resultados "limpos" — AUC 0.77, churn bem separado, insights óbvios |
| **Dev** | `seed=99` | Desenvolvimento e testes | Dados com mais ruído — edge cases, problemas de qualidade mais complexos |
| **Stress** | `seed=777` | Teste de resiliência | Dados intencionalmente ruins — guest checkout 45%, UTM 50% missing |

```bash
# Modo demo (para apresentar ao cliente)
python run_all.py --mode demo --seed 42

# Modo stress (para testar os QA gates)
python run_all.py --mode stress --seed 777
```

---

## 10. Integração com o MVP

Os dados sintéticos se encaixam exatamente no `data/raw/` de cada case:

```
cases/
├── dp-pet-001/
│   └── data/
│       └── raw/
│           ├── orders.csv             ← gerado por pet_generator.py
│           ├── esp_events.csv         ← gerado por pet_generator.py
│           └── subscriptions.csv      ← gerado por pet_generator.py
│
├── dp-moda-001/
│   └── data/raw/
│       ├── orders.csv
│       └── esp_events.csv
│
└── dp-saas-001/
    └── data/raw/
        ├── accounts.csv
        ├── product_usage.csv
        └── leads.csv
```

A partir desse ponto, **o pipeline do MVP roda exatamente como se fossem dados reais**.
Não há path especial para dados sintéticos — o sistema não sabe a diferença.

---

## 11. Stack Técnica do Gerador

```
Python 3.11+
faker==24.x          # geração de dados pessoais em pt_BR
numpy==1.26.x        # distribuições probabilísticas
pandas==2.x          # estrutura de DataFrames
scipy==1.12.x        # distribuições (LogNormal, Poisson, Beta)
pyyaml==6.x          # leitura dos arquivos de configuração
pandera==0.18.x      # validação de schema (mesma lib do MVP)
```

**Sem dependências de ML no gerador** — os dados são gerados puramente com
distribuições estatísticas, não com modelos de ML. Isso garante que os modelos
treinados no pipeline não estejam "treinando em sua própria previsão".

---

## 12. Critérios de Aceitação do Gerador

O gerador está pronto quando:

```
✅ python run_all.py --mode demo --seed 42 roda sem erros em < 60 segundos
✅ Os 3 datasets gerados passam no validate_synthetic.py sem erros críticos
✅ verify_synthetic_realism.ipynb passa todos os checks estatísticos
✅ Os problemas injetados aparecem no qa/injected_issues.json de cada case
✅ O pipeline completo do MVP (DIAG-001 → RETEN-001) roda end-to-end em dados pet
✅ AUC do modelo de churn no case pet está entre 0.70 e 0.82
✅ AUC do lead scoring no case SaaS está entre 0.70 e 0.82
✅ Os score files gerados passam no QA Gate 4 (schema + coverage)
```

---

*Documento gerado em: 2026-05-28*
*Versão 1.0.0 — a ser revisado após primeira execução do gerador*
