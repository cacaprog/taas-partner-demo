# Tasks: Realistic Channel-Differentiated Synthetic Data (DP-PET-001)

**Input**: Design documents from `specs/010-realistic-synthetic-data/`

**Prerequisites**: [plan.md](plan.md) · [spec.md](spec.md) · [research.md](research.md) · [data-model.md](data-model.md) · [quickstart.md](quickstart.md)

**Scope**: 2 modified files (`pet_params.yaml`, `pet_generator.py`) · 1 extended test file · 0 schema changes

## Format: `[ID] [P?] [Story?] Description — file path`

- **[P]**: Can run in parallel (different files / no blocking dependency)
- **[US1/US2/US3]**: Which user story this task belongs to
- File paths are relative to repo root (`demo/`)

---

## Phase 1: Setup (Baseline Confirmation)

**Purpose**: Confirm clean baseline before any modifications are made.

- [X] T001 Run existing pet generator tests to establish a green baseline before any changes: `pytest tests/synthetic/test_pet_generator.py -v` — no file changes, verify all tests pass

**Checkpoint**: Baseline green — safe to begin config and code changes.

---

## Phase 2: Foundational (Config Extension)

**Purpose**: Add new channel modifier keys to config so all three user stories can be implemented.

**⚠️ CRITICAL**: T002 must complete before T003–T010 can begin. Both new modifier dicts go into the same file in a single edit.

- [X] T002 Add `churn_modifier_by_channel` and `frequency_modifier_by_channel` dicts to `synthetic/config/pet_params.yaml` using calibrated values from `specs/010-realistic-synthetic-data/research.md` Decision 2 — place them after the existing `ltv_multiplier_by_channel` block

**Expected YAML addition** (append after `ltv_multiplier_by_channel`):

```yaml
churn_modifier_by_channel:
  referral:      0.60
  email:         0.70
  organic:       0.72
  google_search: 1.00
  meta:          1.15
  other:         1.10
  influencer:    1.25
  tiktok:        1.45

frequency_modifier_by_channel:
  referral:      1.35
  email:         1.25
  organic:       1.20
  google_search: 1.00
  meta:          0.92
  other:         0.90
  influencer:    0.85
  tiktok:        0.75
```

**Checkpoint**: Config extended — generator code changes can now proceed in parallel.

---

## Phase 3: User Story 1 — Cohort Analysis Shows Meaningful Channel Differences (Priority: P1) 🎯 MVP

**Goal**: Wire up the existing `ltv_multiplier_by_channel` (already in config but never applied) and the new `frequency_modifier_by_channel` so that each customer's orders reflect their channel's revenue and reorder quality. This makes the AQUIS-002 cohort curves show statistically distinct LTV curves per channel.

**Independent Test**: Run `pytest tests/synthetic/test_pet_generator.py::test_channel_ltv_differentiation tests/synthetic/test_pet_generator.py::test_channel_frequency_differentiation -v` — both must pass with mean GMV ratio ≥ 1.5× and order count ratio ≥ 1.3× (referral vs. tiktok).

### Implementation for User Story 1

- [X] T003 [US1] In `PetGenerator._generate_customers` in `synthetic/generators/pet_generator.py`, look up `ltv_mult` and `freq_mult` from config for each customer's assigned channel and store them in the customer dict:

  ```python
  ltv_mults = cfg.get("ltv_multiplier_by_channel", {})
  freq_mults = cfg.get("frequency_modifier_by_channel", {})
  # inside the customer loop:
  customers.append({
      ...existing fields...,
      "ltv_mult": ltv_mults.get(channel, 1.0),
      "freq_mult": freq_mults.get(channel, 1.0),
  })
  ```

- [X] T004 [US1] In `PetGenerator._generate_tables` in `synthetic/generators/pet_generator.py`, multiply each order's sampled GMV by the customer's `ltv_mult`. Change the line `gmv = float(self.rng.lognormal(gmv_mu, gmv_sigma))` to `gmv = float(self.rng.lognormal(gmv_mu, gmv_sigma)) * cust["ltv_mult"]`

- [X] T005 [US1] In `PetGenerator._generate_tables` in `synthetic/generators/pet_generator.py`, apply `freq_mult` to the frequency mean before the Poisson draw. Change `freq_mean = profile["rfm"]["frequency_orders"]["mean"]` to `freq_mean = max(1.0, profile["rfm"]["frequency_orders"]["mean"] * cust["freq_mult"])`

- [X] T006 [P] [US1] Add `test_channel_ltv_differentiation` to `tests/synthetic/test_pet_generator.py` — generate with `n_customers=500, seed=42`, group `orders.csv` by `channel_source`, compute mean GMV per order per channel, assert `mean_gmv["referral"] / mean_gmv["tiktok"] >= 1.5`

- [X] T007 [P] [US1] Add `test_channel_frequency_differentiation` to `tests/synthetic/test_pet_generator.py` — reuse n=500 fixture, count orders per `customer_id` per channel, compute mean order count per channel, assert `mean_orders["referral"] / mean_orders["tiktok"] >= 1.3`

**Checkpoint**: US1 complete. Run `pytest tests/synthetic/test_pet_generator.py -v` — all existing + 2 new tests must pass. LTV and frequency differentiation verified numerically.

---

## Phase 4: User Story 2 — Channel Investment Concentration Visible in Volume (Priority: P2)

**Goal**: Validate that the existing `acquisition_channels` weights already produce a realistic volume distribution (no code change required — this story only needs a test to confirm the existing behavior meets SC requirements).

**Independent Test**: Run `pytest tests/synthetic/test_pet_generator.py::test_channel_volume_concentration -v` — must pass with google_search + meta at 40–60% and referral + organic at 8–25% of total customers.

### Implementation for User Story 2

- [X] T008 [US2] Add `test_channel_volume_concentration` to `tests/synthetic/test_pet_generator.py` — reuse `pet_output` fixture (n=300), count distinct `customer_id` per `channel_source`, assert:
  - `(google_search_pct + meta_pct)` is between 0.40 and 0.60
  - `(referral_pct + organic_pct)` is between 0.08 and 0.25
  - (Use wider bands than the spec's 45–55% / 12–18% to account for sampling variance at n=300)

**Checkpoint**: US2 complete — volume distribution validated without any code changes to the generator.

---

## Phase 5: User Story 3 — Channel Churn Rates Differentiated (Priority: P3)

**Goal**: Apply `churn_modifier_by_channel` so customers from low-quality channels (TikTok, Influencer) churn more, and customers from high-quality channels (Referral, Organic) churn less. This makes `channel_source` a predictive feature for RETEN-001.

**Independent Test**: Run `pytest tests/synthetic/test_pet_generator.py::test_channel_churn_differentiation -v` — must pass with lifetime order count ratio referral/tiktok ≥ 1.3× as a proxy for lower churn (n_customers=1000 for statistical stability).

### Implementation for User Story 3

- [X] T009 [US3] In `PetGenerator._generate_customers` in `synthetic/generators/pet_generator.py`, look up `churn_modifier_by_channel` from config and compute effective churn probability with clamping. Add `churn_mult` to the customer dict and use the effective prob in the churn draw:

  ```python
  churn_mults = cfg.get("churn_modifier_by_channel", {})
  # inside the customer loop, after channel assignment:
  churn_mult = churn_mults.get(channel, 1.0)
  effective_churn = min(0.99, max(0.01, profile["churn_prob"] * churn_mult))
  churn = self.rng.random() < effective_churn
  customers.append({
      ...existing fields with churn using effective_churn...,
      "churn_mult": churn_mult,
  })
  ```

- [X] T010 [P] [US3] Add `test_channel_churn_differentiation` to `tests/synthetic/test_pet_generator.py` — generate with `n_customers=1000, seed=42`, count total lifetime orders per `customer_id` from `orders.csv`, group by channel, compute mean lifetime orders per channel, assert `mean_lifetime_orders["referral"] / mean_lifetime_orders["tiktok"] >= 1.3`

**Checkpoint**: US3 complete — all three user stories are now independently implemented and tested.

---

## Phase 6: Polish & Cross-Cutting Validation

**Purpose**: Verify determinism (SC-006), Gate 1 integrity (SC-004), and end-to-end pipeline health.

- [X] T011 [P] Add `test_generator_determinism` to `tests/synthetic/test_pet_generator.py` — run `PetGenerator` twice with identical `seed=42, n_customers=300, mode="demo"`, write both outputs to separate temp dirs, assert that `orders.csv` row count is identical and all values in `gmv` column match exactly

- [X] T012 [P] Run full validation suite per `specs/010-realistic-synthetic-data/quickstart.md` Step 2: `pytest tests/synthetic/test_validate_synthetic.py tests/synthetic/test_pet_generator.py -v` — all tests must pass (Gate 1 + 5 new channel-differentiation tests)

- [X] T013 Regenerate DP-PET-001 in all three modes per `specs/010-realistic-synthetic-data/quickstart.md` Steps 3 and 6: run `python synthetic/run_all.py` for `demo/seed=42`, `dev/seed=99`, and `stress/seed=777` modes; confirm all three complete without errors and row counts are in expected ranges

---

## Dependencies & Execution Order

### Phase Dependencies

```
Phase 1 (Setup / T001)
    └── Phase 2 (Foundational / T002) ← BLOCKS all implementation tasks
            ├── Phase 3 (US1 / T003–T007)  ← Can start as soon as T002 done
            ├── Phase 4 (US2 / T008)        ← Can start as soon as T002 done (no code change)
            └── Phase 5 (US3 / T009–T010)  ← Can start as soon as T002 done
                        └── Phase 6 (Polish / T011–T013) ← Needs T003–T010 all complete
```

### Within Phase 3 (US1)

```
T003 (add ltv_mult, freq_mult to customer dict)
    ├── T004 (apply ltv_mult to GMV)    ← depends on T003
    └── T005 (apply freq_mult to freq)  ← depends on T003
T006 [P] (test LTV ratio)      ← depends on T003 + T004; can run in parallel with T007
T007 [P] (test frequency ratio) ← depends on T003 + T005; can run in parallel with T006
```

### Within Phase 5 (US3)

```
T009 (apply churn_mult to _generate_customers)
    └── T010 (test churn proxy via lifetime orders) ← depends on T009
```

### User Story Independence

- **US1 (P1)**: Depends only on T002 (config). Independently testable via T006 + T007.
- **US2 (P2)**: Depends only on T002 (config). Independently testable via T008. **No code change needed.**
- **US3 (P3)**: Depends only on T002 (config). Independently testable via T010.

---

## Parallel Execution Examples

### After T002 completes — US1, US2, US3 start simultaneously:

```
Parallel track A (US1): T003 → T004 → T005 → [T006 ‖ T007]
Parallel track B (US2): T008 immediately
Parallel track C (US3): T009 → T010
```

### After all US phases complete — Polish runs simultaneously:

```
T011 [P] (determinism test)
T012 [P] (full test suite)
T013    (end-to-end regeneration — run after T011 + T012 pass)
```

---

## Implementation Strategy

### MVP (User Story 1 Only)

1. Complete T001 (baseline)
2. Complete T002 (config — foundational)
3. Complete T003 → T004 → T005 (wire up LTV + frequency modifiers)
4. Complete T006 + T007 (validate LTV and frequency differentiation)
5. **STOP and VALIDATE**: Run `pytest tests/synthetic/test_pet_generator.py -v`
6. If green: the AQUIS-002 cohort curves will already show meaningful LTV differentiation

### Full Delivery

1. MVP (above) → US1 green
2. Add US2 → T008 (test only) → validate volume distribution
3. Add US3 → T009 → T010 → validate churn differentiation
4. Polish → T011 + T012 + T013 → end-to-end validation

---

## Notes

- T006, T007, T008, T010 all require generating data in tests — use `pytest` fixtures with explicit `n_customers` for determinism; T006/T007/T010 should use a **separate** fixture with `n_customers=500` or `n_customers=1000` (not reuse the existing `n_customers=300` fixture, to get statistically stable channel ratios)
- T009 introduces `churn_mult` into the customer dict — it is consumed only within the generator and never written to CSV; no schema change needed
- Commit after each checkpoint to preserve a runnable state before proceeding to the next phase
- SC-005 (budget reallocation recommendation) is validated in T013 by inspecting the AQUIS-002 output manually per `quickstart.md` Step 4 — it is not a unit test
