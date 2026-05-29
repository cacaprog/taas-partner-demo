# Data Model: Synthetic Data Generator

**Branch**: `001-synthetic-data-generator` | **Date**: 2026-05-28

---

## Entity Overview

```
CustomerProfile ──► Customer ──► Order
                              ├──► ESPEvent
                              └──► Subscription (pet only)

AccountProfile ──► Account ──► ProductUsage (SaaS)
                            └──► Lead (SaaS, independent entity)

InjectedIssue (audit record, not a domain entity)
```

---

## E-Commerce Entities (Pet + Moda)

### CustomerProfile

Loaded from YAML config files. Governs the statistical behavior of generated customers.
Not written to output CSVs — used only during generation.

| Field | Type | Constraints |
|-------|------|-------------|
| `name` | str | Unique identifier for the profile archetype |
| `weight` | float | 0 < weight ≤ 1; all profile weights MUST sum to 1.0 ± 0.01 |
| `description` | str | Human-readable description |
| `recency_days_mean` | int | > 0 |
| `recency_days_std` | int | > 0 |
| `frequency_orders_mean` | float | > 0 |
| `frequency_orders_std` | float | > 0 |
| `monetary_ltv_mean` | float | > 0 |
| `monetary_ltv_std` | float | > 0 |
| `churn_prob` | float | 0.0 – 1.0 |
| `churn_type_if_churn` | str | `product` \| `operational` \| `unclear` |

**Invariants**:
- `churn_prob` for high-value profiles (tutor_fiel, champion-equivalent) MUST be < 0.10
- `churn_prob` for churned-archetype profiles MUST be ≥ 0.90
- Profile weights across all profiles for a vertical MUST sum to 1.0

---

### Customer (internal, not written to CSV)

Intermediate representation used during generation. Each customer is assigned a profile
and a deterministic set of behavioral parameters before any orders are generated.

| Field | Type | Constraints |
|-------|------|-------------|
| `customer_id` | str | UUID4; UNIQUE |
| `customer_email` | str | Unique; `pt_BR` locale format |
| `profile_name` | str | Foreign key to CustomerProfile |
| `churn_label` | bool | Derived stochastically from `profile.churn_prob` |
| `churn_type` | str \| None | Set if `churn_label=True` |
| `is_subscriber` | bool | For pet only, per `subscription_club.subscriber_rate` |
| `acquisition_channel` | str | Assigned at creation per channel distribution |
| `first_order_date` | date | Seed for the order generation sequence |

---

### Order (`orders.csv`)

| Field | Type | Nullable | Constraints |
|-------|------|---------|-------------|
| `order_id` | str | No | UUID4; UNIQUE |
| `customer_id` | str | Yes | NULL in `guest_checkout_rate` fraction of rows |
| `customer_email` | str | No | Always present even when customer_id is NULL |
| `order_date` | datetime | No | Within `[history_start, history_end]`; ≤ `snapshot_date` |
| `order_status` | str | No | `completed` (94%) \| `cancelled` (4%) \| `refunded` (2%) |
| `gmv` | float | No | LogNormal; > 0 except injected negative-GMV rows |
| `product_category` | str | No | Pet: `food\|hygiene\|treats\|medicine`; Moda: `basics\|seasonal\|premium` |
| `channel_source` | str | Yes | NULL in `utm_missing_rate` fraction of rows |
| `is_subscription` | bool | No | True only for pet subscribers |
| `utm_source` | str | Yes | Detail of `channel_source`; NULL where channel_source is NULL |

**Moda-only additional fields**:

| Field | Type | Nullable | Constraints |
|-------|------|---------|-------------|
| `first_purchase_category` | str | No | Category of the customer's first order |
| `discount_applied` | bool | No | True in 35% of rows |
| `discount_pct` | float | Yes | 0.05 – 0.60; NULL when `discount_applied=False` |

**Ordering invariants**:
- `order_date` MUST be monotonically non-decreasing per customer within the history window
- `gmv` MUST be > 0 except for deliberate injections (tracked in `injected_issues.json`)
- `order_id` MUST be globally unique across the entire dataset

---

### ESPEvent (`esp_events.csv`)

| Field | Type | Nullable | Constraints |
|-------|------|---------|-------------|
| `customer_id` | str | Yes | NULL in `esp_customer_id_mismatch` fraction (pet only) |
| `customer_email` | str | No | Join key; always present |
| `event_type` | str | No | `open` \| `click` \| `purchase_trigger` \| `unsubscribe` |
| `event_date` | datetime | No | Within `[history_start, snapshot_date]` |
| `campaign_id` | str | Yes | NULL in ~40% of rows |
| `engagement_score` | float | No | 0.0 – 1.0; derived from opens + clicks frequency |

**Behavioral invariant**: `engagement_score` MUST correlate negatively with `churn_label`
of the associated customer (r < -0.30 after join).

---

### Subscription (`subscriptions.csv` — pet only)

| Field | Type | Nullable | Constraints |
|-------|------|---------|-------------|
| `customer_id` | str | No | FK to Customer; UNIQUE (one subscription per customer) |
| `subscription_status` | str | No | `active` \| `paused` \| `cancelled` |
| `start_date` | date | No | ≤ `snapshot_date` |
| `cancellation_date` | date | Yes | NULL unless `status=cancelled`; > `start_date` |
| `cancellation_reason` | str | Yes | `product_change` \| `price` \| `forgot` \| `other`; NULL unless cancelled |
| `product_category` | str | No | Primary subscription category |

---

## SaaS Entities

### AccountProfile

Loaded from `config/saas_params.yaml`. Governs account generation parameters per segment.
Not written to CSV.

| Field | Type | Constraints |
|-------|------|-------------|
| `segment` | str | `smb` \| `mid_market` \| `enterprise` |
| `weight` | float | Weights across segments MUST sum to 1.0 |
| `mrr_min` | float | > 0 |
| `mrr_max` | float | > `mrr_min` |
| `churn_rate_annual` | float | 0.0 – 1.0 |

---

### Account (`accounts.csv`)

| Field | Type | Nullable | Constraints |
|-------|------|---------|-------------|
| `account_id` | str | No | UUID4; UNIQUE |
| `account_name` | str | No | Faker `pt_BR` company name |
| `mrr` | float | No | Within segment MRR range; > 0 |
| `plan` | str | No | `starter` \| `growth` \| `professional` \| `enterprise` |
| `contract_start` | date | No | Within `[history_start, snapshot_date - 30d]` |
| `renewal_date` | date | Yes | NULL in 7% of rows (injected issue); otherwise ≥ `contract_start` |
| `status` | str | No | `active` \| `churned` \| `paused` |
| `cs_owner` | str | No | One of 5 fixed fictional CS rep names |
| `account_segment` | str | No | `smb` \| `mid_market` \| `enterprise` |

**Invariant**: `renewal_date` NULL rate MUST be exactly `renewal_date_missing` (7%) ± 0.5%.

---

### ProductUsage (`product_usage.csv`)

| Field | Type | Nullable | Constraints |
|-------|------|---------|-------------|
| `account_id` | str | No | FK to Account |
| `event_date` | date | No | Daily; last 12 months before `snapshot_date` |
| `login_count` | int | No | ≥ 0; Poisson(λ) where λ depends on churn risk |
| `features_used` | int | No | 0 – 12; lower for churning accounts |
| `session_duration_min` | float | No | ≥ 0 |
| `support_tickets_opened` | int | No | 0 or 1; higher for churning accounts |
| `api_calls` | int | No | ≥ 0 |

**Behavioral invariant**: For accounts with `status=churned`, `login_count` and
`features_used` MUST show a monotonically declining trend in the 90 days before the
simulated churn date (captured in the account's internal churn_date field).

**Injected gap**: A 14-day contiguous gap in `event_date` records MUST be present for
all accounts (simulating the `product_usage_gap_days` outage scenario).

---

### Lead (`leads.csv`)

| Field | Type | Nullable | Constraints |
|-------|------|---------|-------------|
| `lead_id` | str | No | UUID4; UNIQUE |
| `company_name` | str | No | Faker `pt_BR` |
| `contact_name` | str | No | Faker `pt_BR` |
| `contact_title` | str | No | One of: CMO, Head of Growth, VP Sales, CEO, Founder |
| `company_size` | str | No | `1-10` \| `11-50` \| `51-200` \| `201-500` |
| `vertical` | str | No | Industry sector (Faker-derived) |
| `lead_source` | str | No | Per `lead_sources` distribution |
| `created_date` | date | No | Within history window |
| `demo_requested` | bool | No | |
| `free_trial_active` | bool | No | |
| `pricing_page_visits` | int | No | ≥ 0 |
| `email_clicks_3d` | int | No | ≥ 0 |
| `converted` | bool | No | Target variable; 12% ± 1.5% positive rate |
| `conversion_date` | date | Yes | NULL unless `converted=True` |
| `days_to_conversion` | int | Yes | NULL unless `converted=True`; ≥ 1 |

**Signal invariant**: `converted=True` leads MUST have statistically higher rates of
`demo_requested`, `free_trial_active`, and `pricing_page_visits ≥ 3` than `converted=False`
leads (validated by point-biserial correlation > 0.20 per signal).

---

## QA / Audit Entity

### InjectedIssue (`qa/injected_issues.json` per case)

| Field | Type | Constraints |
|-------|------|-------------|
| `id` | str | `{vertical}-issue-{NNN}`; UNIQUE |
| `type` | str | `guest_checkout` \| `utm_missing` \| `duplicate_orders` \| `esp_mismatch` \| `renewal_missing` \| `mrr_mismatch` \| `usage_gap` \| `negative_gmv` \| `future_date` \| `discount_flag_missing` \| `subscription_inconsistency` \| `account_contact_unlinked` |
| `description` | str | Human-readable description of what was injected |
| `rate` | float | Fraction of rows affected |
| `expected_finding` | str | Text describing what DIAG-001 should report |
| `severity` | str | `low` \| `medium` \| `high` \| `blocking` |
| `affected_table` | str | CSV filename affected |
| `affected_column` | str \| None | Column affected, or null for structural issues |

---

## State Transitions

### Customer Churn Trajectory

```
[ACTIVE] ─────────────── no churn ──────────────► [ACTIVE at snapshot]
   │
   └── churn_label=True
         │
         ├── window elapsed → [CHURNED] (recency_days > churn_window)
         ├── declining frequency → [AT_RISK] (risco_alto profile)
         └── long inactivity → [INACTIVE_REACTIVATABLE] (inativo_reativavel)
```

### SaaS Account Usage Decline (churning accounts)

```
[NORMAL_USAGE] → [DECLINING] (starts 90d before churn_date) → [MINIMAL] → [CHURNED]
  login=4-5/wk    login=2-3/wk                                  login=0-1/wk
  features=7       features=4                                     features=1-2
```
