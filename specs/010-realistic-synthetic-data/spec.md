# Feature Specification: Realistic Channel-Differentiated Synthetic Data for DP-PET-001

**Feature Branch**: `010-realistic-synthetic-data`

**Created**: 2026-06-16

**Status**: Draft

**Input**: User description: "what if we create a more realistic synthetic data? Analysing DP-PET-001 cohort by channel, each is so close, like the same results, but on real world not each channel receive the same investment, not each channel bring the same LTV."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Cohort Analysis Shows Meaningful Channel Differences (Priority: P1)

A data scientist or analyst runs the AQUIS-002 cohort analysis on DP-PET-001 synthetic data. Currently, retention rates and LTV curves across all acquisition channels (Google Search, Meta, TikTok, Referral, Email, Organic, Influencer, Other) are nearly identical, making the demo look implausible and unconvincing for prospects.

After this feature, each channel produces cohort curves that reflect real-world behavior: high-investment channels like Google Search and Meta bring many customers but with lower LTV and higher churn; channels like Referral and Organic bring fewer customers with higher LTV and stronger retention; performance channels like TikTok skew toward younger, lower-LTV cohorts.

**Why this priority**: This is the root problem — the demo narrative breaks down if a prospect notices that every channel produces the same customer quality regardless of investment level. P1 because it directly affects the believability of the demo.

**Independent Test**: Run `run_aquis002.py` for DP-PET-001, open the cohort curves XLSX, and verify that at least 3 channels show statistically distinct retention and LTV curves at M3, M6, and M12 windows.

**Acceptance Scenarios**:

1. **Given** the DP-PET-001 synthetic dataset is regenerated, **When** AQUIS-002 cohort analysis runs and produces `01_cohort_curves.xlsx`, **Then** retention at M12 differs by at least 15 percentage points between the best-performing channel (e.g., Referral) and the worst-performing channel (e.g., TikTok).

2. **Given** the cohort analysis is complete, **When** LTV at M12 is compared across channels, **Then** channels with documented higher LTV multipliers (Referral: 1.45×, Organic: 1.28×) show proportionally higher average revenue per customer than channels with lower multipliers (TikTok: 0.72×, Meta: 0.91×).

3. **Given** the synthetic data passes schema validation (Gate 1 and Gate 2), **When** the data is inspected, **Then** each channel shows a different distribution of order frequency and average order value, consistent with their LTV multiplier.

---

### User Story 2 - Channel Investment Concentration Is Visible in Volume (Priority: P2)

When analyzing channel volume, the number of customers per channel should reflect realistic marketing budget concentration: paid channels (Google Search, Meta) dominate in volume because more budget is allocated there, while high-quality channels (Referral, Organic) represent smaller but more valuable cohorts.

**Why this priority**: Without investment-driven volume concentration, the budget reallocation recommendation in AQUIS-002 (Deliverable 3) lacks a credible baseline. A prospect seeing equal volume across all channels would immediately dismiss the analysis.

**Independent Test**: After data regeneration, check that the top 2 channels by customer count (Google Search + Meta) account for 40–55% of total customers, while Referral and Organic together represent fewer than 20% — and these smaller cohorts show superior retention and LTV metrics.

**Acceptance Scenarios**:

1. **Given** DP-PET-001 data is generated, **When** customer counts per channel are tabulated, **Then** Google Search + Meta together represent 45–55% of all customers, and Referral + Organic together represent 12–18%.

2. **Given** the channel volume distribution is as above, **When** the budget reallocation recommendation is generated, **Then** it correctly identifies Referral and Organic as underinvested channels with superior ROI, and TikTok as a high-volume/low-quality channel ripe for budget reduction.

---

### User Story 3 - Channel Churn Rates Are Differentiated (Priority: P3)

Each acquisition channel should produce customers with a distinct churn probability that reflects the channel's typical customer intent and quality. Performance-driven paid channels attract more price-sensitive customers with higher churn; organic and referral channels attract customers with genuine product interest and lower churn.

**Why this priority**: Differentiated churn rates make the retention model (RETEN-001) more realistic and the segment-level winback playbook more actionable. Without it, the model struggles to identify channel as a predictive feature.

**Independent Test**: After regeneration, compute churn rate by channel. Referral and Organic churn rates should be at least 8 percentage points lower than TikTok and Influencer churn rates.

**Acceptance Scenarios**:

1. **Given** customers are generated with channel-specific churn probabilities, **When** churn labels are computed, **Then** Referral channel churn rate is ≤ 12% and TikTok channel churn rate is ≥ 25%.

2. **Given** churn rates differ meaningfully by channel, **When** the churn model is trained (RETEN-001), **Then** `channel_source` appears as a non-trivial feature with measurable importance in the model.

---

### Edge Cases

- What happens when a channel with a low customer count (e.g., Referral with ~5% share) produces too few customers to build a statistically valid cohort at M12? The cohort builder already flags this as "insufficient data" — this behavior must be preserved and tested.
- What happens when `ltv_multiplier_by_channel` values are applied and produce order GMVs outside the schema's valid range? The `pandera` validators must still pass Gate 1 without schema errors for the modified distributions.
- What if channel-specific parameters conflict with profile-level parameters (e.g., a `tutor_fiel` profile with high LTV from TikTok)? Channel modifiers must compound with profile-level attributes, not override them entirely, so that the data remains internally consistent.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The `PetGenerator` MUST apply `ltv_multiplier_by_channel` from `pet_params.yaml` to each customer's order GMV values during data generation, so that customers acquired via high-LTV channels produce proportionally higher revenue per order across their lifetime.

- **FR-002**: The `pet_params.yaml` MUST include a `churn_modifier_by_channel` mapping that adjusts per-customer churn probability multiplicatively relative to the base profile churn rate (e.g., referral: 0.60 means 40% lower churn than profile baseline; tiktok: 1.45 means 45% higher churn).

- **FR-003**: The `PetGenerator` MUST apply `churn_modifier_by_channel` during customer generation, compounding with (not replacing) the profile-level `churn_prob`.

- **FR-004**: The `pet_params.yaml` MUST include a `frequency_modifier_by_channel` mapping that scales the expected number of orders per customer per channel (e.g., organic: 1.20 means 20% more orders than profile baseline; tiktok: 0.75 means 25% fewer).

- **FR-005**: The `PetGenerator` MUST apply `frequency_modifier_by_channel` to each customer's order count sampling, compounding with profile-level frequency parameters.

- **FR-006**: The acquisition volume distribution (existing `acquisition_channels` weights in `pet_params.yaml`) MUST remain unchanged, preserving the current budget-concentration reality (google_search: 0.28, meta: 0.22, tiktok: 0.14, etc.).

- **FR-007**: All generated datasets MUST continue to pass existing `pandera` schema validators (Gate 1) without requiring schema changes. New parameters only affect the statistical distribution of values, not the schema itself.

- **FR-008**: The generator MUST remain deterministic given the same seed, so that the `demo` (seed=42), `dev` (seed=99), and `stress` (seed=777) modes each produce stable, reproducible datasets.

- **FR-009**: Existing injected data quality issues (guest checkout rate, UTM missing rate, ESP mismatch, etc.) MUST continue to apply as defined in `pet_params.yaml` without modification.

### Key Entities

- **Channel Configuration** (`pet_params.yaml`): Extended with `churn_modifier_by_channel` and `frequency_modifier_by_channel` dictionaries, each mapping channel names (matching existing `acquisition_channels` keys) to numeric multipliers. `ltv_multiplier_by_channel` already exists but is currently unused in generation logic.

- **Customer Record** (in-memory during generation): Gains effective churn probability and effective order frequency computed as the product of profile-level parameters and channel-level modifiers.

- **Order Record** (`orders.csv`): GMV values are scaled by the customer's `ltv_multiplier_by_channel` at generation time, producing a realistic per-channel revenue distribution.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Cohort analysis at M12 shows a retention spread of at least 15 percentage points between the best-performing channel (Referral or Organic) and the worst-performing channel (TikTok or Other), measured directly from `01_cohort_curves.xlsx`.

- **SC-002**: Average LTV at M12 for Referral customers is at least 1.5× higher than average LTV at M12 for TikTok customers, reflecting the documented LTV multiplier differential (1.45 vs. 0.72).

- **SC-003**: Churn rate for Referral channel is ≤ 12% and churn rate for TikTok channel is ≥ 25%, making channel a meaningful predictor in the retention model.

- **SC-004**: All three generator modes (`demo`, `dev`, `stress`) produce data that passes Gate 1 schema validation with 0 critical schema errors introduced by the new channel modifiers.

- **SC-005**: The AQUIS-002 budget reallocation recommendation (Deliverable 3) identifies at least one paid channel as overinvested and at least one organic/referral channel as underinvested, based solely on the generated data — without manual tuning of the output template.

- **SC-006**: Re-running the generator with the same seed produces identical output files (byte-level determinism), verifying that the new modifiers do not introduce non-determinism.

## Assumptions

- The existing `ltv_multiplier_by_channel` values in `pet_params.yaml` (referral: 1.45, tiktok: 0.72, etc.) are directionally correct and only need to be applied in the generation logic — no changes to these values are assumed unless the resulting data fails success criteria.
- Channel modifier application order is: base profile parameter × channel modifier = effective parameter. Both multipliers are always positive (no channel should produce zero or negative frequency/churn).
- The `churn_modifier_by_channel` for each channel is initialized proportional to the inverse of the `ltv_multiplier_by_channel` for that channel (higher LTV channels tend to have lower churn), giving a reasonable starting set of values that can be tuned.
- `frequency_modifier_by_channel` initial values mirror the `ltv_multiplier_by_channel` (higher LTV channels also reorder more frequently), since frequency is a primary driver of cumulative LTV.
- The budget reallocation recommendation in AQUIS-002 is driven by the pipeline's own analysis of the generated data — this feature does not modify the pipeline logic, only the data inputs.
- Changes are scoped to `synthetic/config/pet_params.yaml` and `synthetic/generators/pet_generator.py` only. No changes to shared pipeline code, validators, or output builders are required.
