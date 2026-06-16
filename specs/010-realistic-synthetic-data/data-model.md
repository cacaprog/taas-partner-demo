# Data Model: Realistic Channel-Differentiated Synthetic Data

**Feature**: `010-realistic-synthetic-data`
**Phase**: 1 — Design
**Date**: 2026-06-16

## Overview

This feature extends the DP-PET-001 synthetic data configuration with two new channel-level
modifier maps. No new output columns are introduced. No schema changes are required. The
changes affect only the statistical distributions of existing fields.

---

## Config Extension: `pet_params.yaml`

### New Keys

#### `churn_modifier_by_channel`

A map from channel name → float multiplier applied to the profile-level `churn_prob` at
customer generation time. All keys must match the keys present in `acquisition_channels`.

```yaml
churn_modifier_by_channel:
  referral:      0.60   # 40% lower churn than profile baseline
  email:         0.70
  organic:       0.72
  google_search: 1.00   # baseline (no change)
  meta:          1.15
  other:         1.10
  influencer:    1.25
  tiktok:        1.45   # 45% higher churn than profile baseline
```

**Constraints**:
- All values MUST be positive floats (> 0)
- All 8 channel keys MUST be present (matching `acquisition_channels` keys exactly)
- Effective churn = `min(0.99, max(0.01, profile_churn × modifier))` — clamped in code

#### `frequency_modifier_by_channel`

A map from channel name → float multiplier applied to the profile-level `frequency_orders.mean`
at order generation time.

```yaml
frequency_modifier_by_channel:
  referral:      1.35   # 35% more orders than profile baseline
  email:         1.25
  organic:       1.20
  google_search: 1.00   # baseline (no change)
  meta:          0.92
  other:         0.90
  influencer:    0.85
  tiktok:        0.75   # 25% fewer orders than profile baseline
```

**Constraints**:
- All values MUST be positive floats (> 0)
- All 8 channel keys MUST be present
- Effective freq_mean = `max(1.0, profile_freq_mean × modifier)` — clamped in code

#### `ltv_multiplier_by_channel` (existing — now wired up)

Already present in `pet_params.yaml`. Applied to each order's sampled GMV value in
`_generate_tables`. No change to the YAML values; only the generator logic changes.

```yaml
ltv_multiplier_by_channel:
  referral:      1.45   # each order is 45% higher GMV than the lognormal draw
  email:         1.32
  organic:       1.28
  google_search: 1.00
  meta:          0.91
  influencer:    0.85
  other:         0.90
  tiktok:        0.72
```

---

## In-Memory Entity: Customer Record (during generation)

The customer dict built in `_generate_customers` is extended with two pre-computed effective
parameters. These values are consumed immediately in `_generate_tables` and never written to
any output file.

| Field | Type | Source | Change |
|-------|------|--------|--------|
| `customer_id` | str (UUID4) | gen_uuid() | Unchanged |
| `customer_email` | str | Faker | Unchanged |
| `profile` | dict | sample_profile() | Unchanged |
| `churn_label` | bool | NEW: `rng.random() < effective_churn_prob` | **Modified**: uses effective prob |
| `churn_type` | str \| None | profile["churn_type_if_churn"] | Unchanged |
| `is_subscriber` | bool | rng.random() < sub_rate | Unchanged |
| `channel` | str | rng.choice(channels, p=weights) | Unchanged |
| `first_order_date` | pd.Timestamp | rng.uniform over history window | Unchanged |
| `effective_churn_prob` | float | `clamp(profile_churn × churn_modifier)` | **NEW** (in-memory only) |
| `ltv_mult` | float | `ltv_multiplier_by_channel[channel]` | **NEW** (in-memory only) |
| `freq_mult` | float | `frequency_modifier_by_channel[channel]` | **NEW** (in-memory only) |

---

## Output File: `orders.csv` (modified distributions)

Schema is unchanged. The `gmv` column distribution shifts per-channel.

| Column | Type | Change |
|--------|------|--------|
| `order_id` | str (UUID4) | Unchanged |
| `customer_id` | str \| None | Unchanged |
| `customer_email` | str | Unchanged |
| `order_date` | date | Unchanged |
| `order_status` | str (completed/cancelled/refunded) | Unchanged |
| `gmv` | float | **Modified**: sampled value × `ltv_mult` |
| `product_category` | str | Unchanged |
| `channel_source` | str | Unchanged |
| `is_subscription` | bool | Unchanged |
| `utm_source` | str \| None | Unchanged |

**GMV shift**: A customer from the `referral` channel will have each order GMV scaled by 1.45×
relative to the lognormal draw. A TikTok customer's GMV will be scaled by 0.72×. The lognormal
distribution parameters (`gmv_mu`, `gmv_sigma`) are computed once from the global
`avg_order_value` config and remain unchanged — only the per-order draw is scaled.

---

## Output Files: `esp_events.csv`, `subscriptions.csv`

**Indirectly affected** — no schema or column changes. The `churn_label` for each customer
influences ESP event beta parameters and subscription status generation, both of which now
reflect the channel-adjusted churn probability. The distributions shift; the schemas do not.

---

## State Transitions

No state machine. The generator is a one-shot process: config → in-memory customers → CSV files.

---

## Validation Rules (enforced by existing pandera schemas)

All existing validation rules remain in force. The channel modifiers are designed so that
output distributions stay within currently-validated ranges:

| Rule | Impact of modifiers |
|------|---------------------|
| `gmv` > 0 for `completed` orders | GMV × positive_mult stays positive; injected negative GMV remains |
| `order_date` within history window | Unchanged |
| `order_status` in {completed, cancelled, refunded} | Unchanged |
| `engagement_score` in [0, 1] | Unchanged (derived from churn_label, not from channel directly) |
| `subscription_status` in {active, paused, cancelled, unknown} | Unchanged |
