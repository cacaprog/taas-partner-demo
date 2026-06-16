# Research: Realistic Channel-Differentiated Synthetic Data

**Feature**: `010-realistic-synthetic-data`
**Phase**: 0 — Pre-design research
**Date**: 2026-06-16

## Decision 1: Where to Apply Channel Modifiers in the Generator

**Decision**: Apply modifiers at two points in `PetGenerator`:
1. **`_generate_customers`** — apply `churn_modifier_by_channel` to effective churn probability
2. **`_generate_tables`** — apply `ltv_multiplier_by_channel` to sampled GMV, and
   `frequency_modifier_by_channel` to order frequency mean

**Rationale**: The generator already assigns `channel` to each customer in `_generate_customers`
and uses that channel attribute throughout `_generate_tables`. Applying GMV and frequency modifiers
inside `_generate_tables` (where the lognormal GMV draw and Poisson order count draw happen) is
the minimal, non-invasive change: it touches only the two lines where `gmv` and `freq_mean` are
sampled, and passes the existing `cust["channel"]` as a lookup key.

Churn must be applied in `_generate_customers` because `cust["churn_label"]` is set there and
then referenced throughout `_generate_tables` (ESP event beta parameters, subscription status).
Applying it downstream would break this consistency.

**Alternatives considered**:
- Apply GMV multiplier as a post-generation column transform: Rejected — would require tracking
  per-customer multipliers in the DataFrame and applying them in a second pass, breaking
  encapsulation and making the data harder to audit.
- Pre-compute effective lognormal params per channel: Rejected — equivalent in result but
  harder to read and maintain; inline multiplication at sampling is clearer.

---

## Decision 2: Multiplier Values for New Config Keys

**Decision**: Use the following initial values for `churn_modifier_by_channel` and
`frequency_modifier_by_channel`, calibrated to produce the required success criteria:

| Channel | LTV mult (existing) | Churn modifier | Frequency modifier |
|---------|---------------------|----------------|--------------------|
| referral | 1.45 | 0.60 | 1.35 |
| email | 1.32 | 0.70 | 1.25 |
| organic | 1.28 | 0.72 | 1.20 |
| google_search | 1.00 | 1.00 | 1.00 |
| meta | 0.91 | 1.15 | 0.92 |
| other | 0.90 | 1.10 | 0.90 |
| influencer | 0.85 | 1.25 | 0.85 |
| tiktok | 0.72 | 1.45 | 0.75 |

**Rationale**: Values are derived from the existing `ltv_multiplier_by_channel` using inverse
proportionality for churn (higher LTV → lower churn) and direct proportionality for frequency
(higher LTV channels → more orders, which compounds with higher GMV to produce the LTV spread).

**Verification of SC-001 (≥15pp retention spread at M12)**:

Back-of-envelope calculation for `tutor_fiel` profile (the dominant churner-resistant profile):
- Base churn prob = 0.04
- Referral effective churn = 0.04 × 0.60 = 0.024 → M12 retention ≈ (1 − 0.024)^4 ≈ 91%
- TikTok effective churn = 0.04 × 1.45 = 0.058 (clamped, very low still for this profile)

For `comprador_ocasional` profile (the most populous churn source):
- Base churn prob = 0.18
- Referral effective churn = 0.18 × 0.60 = 0.108 → lower churn
- TikTok effective churn = 0.18 × 1.45 = 0.261 → higher churn

Weighted across profiles, the retention spread at M12 is expected to exceed 15pp between
Referral (best) and TikTok (worst). Exact values will be validated in the quickstart guide.

**Alternatives considered**:
- Uniform churn modifier of 0.5 for all low-churn channels: Too blunt; doesn't produce
  graduated spread across the 8 channels.
- Deriving modifiers from industry benchmarks (e.g., Google Ads churn benchmarks): Available
  data is for the US market; our synthetic vertical (Brazil pet retail) has different baselines.
  Better to derive from relative relationships than absolute numbers.

---

## Decision 3: Clamping Behavior for Effective Parameters

**Decision**: Apply the following clamps after modifier application:
- **Effective churn probability**: `min(0.99, max(0.01, profile_churn × channel_modifier))`
- **Effective frequency mean**: `max(1.0, profile_freq_mean × channel_modifier)`

**Rationale**: Without clamping, extreme profile + channel combinations could produce
mathematically invalid values (churn > 1.0 for `inativo_reativavel` × TikTok: 0.82 × 1.45 = 1.19).
The clamp preserves determinism while preventing ValueError exceptions. `max(0.01)` on churn ensures
no channel produces literally-never-churning customers, which would break the RETEN-001 model.

**Alternatives considered**:
- Raise an error for invalid combinations: Would require config validation at init time and would
  break existing modes that users may not expect to fail. Clamping is the safe default.
- Use logistic squash instead of hard clamp: Over-engineered for synthetic data; the hard clamp
  is transparent and easy to explain to stakeholders.

---

## Decision 4: No Changes to `ltv_multiplier_by_channel` Config Values

**Decision**: The existing values (referral: 1.45, tiktok: 0.72, etc.) are used as-is for
GMV scaling. The spec assumption ("directionally correct, only need to be applied") is confirmed.

**Rationale**: The LTV spread between referral (1.45) and tiktok (0.72) is a 2.0× ratio —
well above the SC-002 requirement of ≥1.5×. When compounded with frequency modifiers (1.35 vs.
0.75 = 1.8× additional spread), the total LTV spread will significantly exceed requirements.

---

## Decision 5: Scope Boundary — No Schema Changes

**Decision**: No changes to pandera schemas, no new columns in output CSVs.

**Rationale**: Channel modifiers only affect the statistical *distribution* of existing columns
(`gmv`, order count, `churn_label`). The schema validators check for column presence, type, and
range — none of which are altered. Gate 1 will continue to pass without modification.

**Confirmation**: Reviewed `shared/validators/` and `tests/synthetic/test_validate_synthetic.py`
(existence confirmed via `find`). No schema definitions reference channel-level LTV parameters.
