---
description: "Task list for synthetic data generator implementation"
---

# Tasks: Synthetic Data Generator

**Input**: Design documents from `specs/001-synthetic-data-generator/`

**Prerequisites**: plan.md ✅, spec.md ✅, data-model.md ✅, contracts/cli-contracts.md ✅,
research.md ✅, quickstart.md ✅

**Tech stack**: Python 3.11+, faker 24.x, numpy 1.26.x, pandas 2.x, scipy 1.12.x,
pyyaml 6.x, pandera 0.18.x, pytest

**Tests**: Included — schema, reproducibility, statistical properties, and injection
rate validation tests are all required to meet the acceptance criteria in spec.md.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[US?]**: Which user story this task belongs to
- All paths are relative to repository root

---

## Phase 1: Setup

**Purpose**: Create the full directory structure and all YAML config/profile files.
No Python code yet — just the filesystem skeleton and parameter files.

- [X] T001 Create `synthetic/` directory tree: `generators/`, `config/`, `profiles/`, `validators/`, `notebooks/`
- [X] T002 Create `tests/synthetic/` directory with empty `__init__.py` files at each level
- [X] T003 [P] Create `synthetic/config/global_params.yaml` with all fields from contracts/cli-contracts.md §Config (history window, seed, locale, injection rates, scale params)
- [X] T004 [P] Create `synthetic/config/pet_params.yaml` with vertical params from SYNTH-SPEC-001 §3.1 (GMV range, reorder cycles, product categories, churn config, subscription club, acquisition channels, LTV multipliers)
- [X] T005 [P] Create `synthetic/config/moda_params.yaml` with vertical params (GMV range, reorder cycles, seasonality multipliers, churn config, acquisition channels, LTV multipliers, RFM segments)
- [X] T006 [P] Create `synthetic/config/saas_params.yaml` with vertical params (ARR range, account segments, churn rates by segment, product health signals, lead conversion signals, lead sources)
- [X] T007 [P] Create `synthetic/profiles/pet_customer_profiles.yaml` with all 6 archetypes from data-model.md (tutor_fiel, comprador_ocasional, novo_cliente, risco_alto, inativo_reativavel, churned) — with weights summing to 1.0
- [X] T008 [P] Create `synthetic/profiles/moda_customer_profiles.yaml` with 7 RFM segment archetypes from moda_params (champion 0.08, loyal 0.16, potential 0.22, new 0.19, at_risk 0.18, hibernating 0.11, lost 0.06)
- [X] T009 [P] Create `synthetic/profiles/saas_account_profiles.yaml` with 3 segment archetypes (smb 0.62, mid_market 0.30, enterprise 0.08) and per-segment churn rates from data-model.md

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that all three generators depend on. MUST be complete
before any user story work begins.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T010 Implement `synthetic/generators/base_generator.py` — abstract base class with: `__init__(seed, config_path)` loading global + vertical config; `_build_rng()` using `numpy.random.default_rng(seed)`; `_build_faker()` using `Faker("pt_BR")` + `Faker.seed(seed)`; `inject_issues(df, issues_config) -> (DataFrame, list[InjectedIssue])`; `write_injected_issues(case_id, seed, mode, issues_list)` writing to `cases/{case-id}/qa/injected_issues.json`; abstract `generate() -> dict[str, DataFrame]`
- [X] T011 Implement `synthetic/validators/validate_synthetic.py` — CLI per contracts/cli-contracts.md §validate_synthetic.py: load production pandera schema for case_id; run schema_compliance, customer_id_fill_rate, history_months checks; load `qa/injected_issues.json` and verify each expected finding is detectable; output JSON report to stdout; exit codes 0/1/2
- [X] T012 Create `synthetic/notebooks/verify_synthetic_realism.ipynb` skeleton — empty notebook with section headers for each vertical's statistical checks (to be filled in Phase 6)

**Checkpoint**: Base class, validator, and notebook skeleton ready — user story phases can now begin in parallel.

---

## Phase 3: User Story 1 — Generate Demo-Ready Datasets (Priority: P1) 🎯 MVP

**Goal**: A single `python synthetic/run_all.py --mode demo --seed 42` command generates
all required CSV files in under 60 seconds with correct schemas and plausible statistics.

**Independent Test**: Run `python synthetic/run_all.py --mode demo --seed 42`, then
`python synthetic/validators/validate_synthetic.py --case-id dp-pet-001 --data-dir cases/dp-pet-001/data/raw/`
→ `all_passed: true`. Run twice and diff outputs → identical.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation of T014–T018**

- [X] T013 [P] [US1] Schema compliance test for pet case in `tests/synthetic/test_pet_generator.py` — assert all required columns present, types correct, no unexpected nulls in non-nullable fields; assert `order_date` within `[history_start, snapshot_date]`; assert `gmv > 0` (pre-injection)
- [X] T014 [P] [US1] Schema compliance test for moda case in `tests/synthetic/test_moda_generator.py` — same structure as T013 plus moda-specific columns (`discount_applied`, `discount_pct`, `first_purchase_category`)
- [X] T015 [P] [US1] Schema compliance test for SaaS case in `tests/synthetic/test_saas_generator.py` — assert `accounts.csv`, `product_usage.csv`, `leads.csv` each have required columns; assert `mrr > 0`; assert `converted` rate is 0.12 ± 0.02
- [X] T016 [P] [US1] Reproducibility test in `tests/synthetic/test_statistical_properties.py` — run pet generator twice with seed=42, assert DataFrame equality row-by-row using `pd.testing.assert_frame_equal`

### Implementation for User Story 1

- [X] T017 [P] [US1] Implement `synthetic/generators/pet_generator.py` — extend BaseGenerator: generate customers from `pet_customer_profiles.yaml` using profile weights; generate orders per customer using LogNormal GMV, reorder cycle gaps (Normal-clipped per category), seasonality-free schedule; generate `esp_events.csv` with engagement_score correlated to churn_label; generate `subscriptions.csv` for `is_subscriber=True` customers; write all DataFrames to `--output` dir
- [X] T018 [P] [US1] Implement `synthetic/generators/moda_generator.py` — extend BaseGenerator: generate customers with 7 RFM archetypes; generate orders applying monthly seasonality multipliers from config; add moda-specific columns (`first_purchase_category`, `discount_applied`, `discount_pct` at 35%); generate `esp_events.csv`; write to `--output` dir
- [X] T019 [P] [US1] Implement `synthetic/generators/saas_generator.py` — extend BaseGenerator: generate accounts per segment with MRR from LogNormal within segment bounds; generate `product_usage.csv` with daily records; implement usage decline pattern for churning accounts (monotonically decreasing `login_count` + `features_used` over 90 days before churn_date); generate `leads.csv` with 12% ± 1.5% conversion rate; signal correlations per `conversion_signals` config; write to `--output` dir
- [X] T020 [US1] Implement `synthetic/run_all.py` — CLI per contracts/cli-contracts.md: accept `--mode`, `--seed`, `--output-dir`; map mode to default seed; instantiate all three generators in sequence; print progress to stdout; print completion summary with elapsed time; exit 0 on success (depends on T017, T018, T019)

**Checkpoint**: `python synthetic/run_all.py --mode demo --seed 42` completes in < 60s,
all three cases generate valid CSV files, T013–T016 tests pass.

---

## Phase 4: User Story 2 — Inject Realistic Data Quality Problems (Priority: P2)

**Goal**: Each generated dataset contains the specified data-quality issues at declared
rates; every injected issue is documented in `qa/injected_issues.json` and detectable
by `validate_synthetic.py`.

**Independent Test**: After demo-mode generation, read `cases/dp-pet-001/qa/injected_issues.json`
→ 4 issues listed. Run `validate_synthetic.py --case-id dp-pet-001` →
`injected_issues_detected: 4 / injected_issues_total: 4`.

### Tests for User Story 2

> **NOTE: Write these tests FIRST, ensure they FAIL before T022–T026**

- [X] T021 [P] [US2] Injection rate test in `tests/synthetic/test_validate_synthetic.py` — after generating pet case with seed=42, assert `customer_id` NULL rate is 0.28 ± 0.01; assert `channel_source` NULL rate is 0.22 ± 0.01
- [X] T022 [P] [US2] Issue discovery test in `tests/synthetic/test_validate_synthetic.py` — run `validate_synthetic.py` on generated pet case; assert `injected_issues_detected == injected_issues_total`; assert each issue `id` in `injected_issues.json` maps to a detectable finding
- [X] T023 [P] [US2] SaaS injection test in `tests/synthetic/test_saas_generator.py` — assert `renewal_date` NULL rate is 0.07 ± 0.005 in `accounts.csv`; assert 14-day usage gap exists in `product_usage.csv`; assert MRR mismatch rows exist in expected proportion

### Implementation for User Story 2

- [X] T024 [P] [US2] Add all pet-specific issue injections to `synthetic/generators/pet_generator.py` — call `inject_issues()` from base with: `guest_checkout` (NULL `customer_id` at 28%); `utm_missing` (NULL `channel_source` at 22%); `esp_customer_id_mismatch` (NULL `customer_id` in `esp_events.csv` at 8%); `subscription_status_inconsistency` (conflicting status at 4%); `negative_gmv` (0.8%); `order_date_future` (0.5%); write `injected_issues.json` via base method
- [X] T025 [P] [US2] Add all moda-specific issue injections to `synthetic/generators/moda_generator.py` — `guest_checkout` (33%); `utm_missing` (31%); `duplicate_orders` (2% rows duplicated); `discount_flag_missing` (15% of rows with `discount_applied=None`); write `injected_issues.json`
- [X] T026 [P] [US2] Add all SaaS-specific issue injections to `synthetic/generators/saas_generator.py` — `renewal_date_missing` (7% of accounts); `mrr_crm_financial_mismatch` (11% with fabricated alternate MRR column); `account_contact_not_linked` (9% of leads without `account_id`); `product_usage_gap_days` (14-day gap for all accounts); write `injected_issues.json`
- [X] T027 [US2] Verify `injected_issues.json` schema in all three generators conforms to contracts/cli-contracts.md §injected_issues.json — all required fields present, severity values valid (depends on T024, T025, T026)

**Checkpoint**: All three cases generate their `injected_issues.json`; T021–T023 tests pass;
`validate_synthetic.py` detects 100% of injected issues.

---

## Phase 5: User Story 3 — Stress Mode for QA Gate Testing (Priority: P3)

**Goal**: `--mode stress --seed 777` generates datasets that cause `scripts/validate-inputs.py`
to emit Gate 1 `status: BLOCKED` on at least two threshold violations per vertical.

**Independent Test**: Run `python synthetic/run_all.py --mode stress --seed 777`,
then `python scripts/validate-inputs.py --case-id dp-pet-001` → `status: BLOCKED`
with `customer_id_fill_rate < 0.60` as a blocking issue.

### Tests for User Story 3

> **NOTE: Write these tests FIRST, ensure they FAIL before T029–T031**

- [X] T028 [P] [US3] Stress mode rate test in `tests/synthetic/test_statistical_properties.py` — generate pet case with stress config (seed=777); assert `customer_id` NULL rate ≥ 0.45; assert `channel_source` NULL rate ≥ 0.50
- [ ] T029 [P] [US3] Gate 1 blocking test in `tests/synthetic/test_statistical_properties.py` — after stress-mode generation, parse Gate 1 report output; assert `status == "BLOCKED"` and at least one `blocking_issue` entry referencing `customer_id_fill_rate`

### Implementation for User Story 3

- [X] T030 [US3] Implement mode-based config override in `synthetic/run_all.py` — map `--mode stress` to override injection rates in all generators: pet/moda `guest_checkout_rate=0.45`, `utm_missing_rate=0.50`; SaaS `renewal_date_missing=0.15`, `mrr_crm_financial_mismatch=0.20`; keep `--seed 777` as default for stress mode (depends on T020)
- [X] T031 [US3] Validate that `--seed` CLI flag overrides mode default in `synthetic/run_all.py` — passing `--mode demo --seed 99` MUST use seed 99, not 42; add test to `tests/synthetic/test_statistical_properties.py`

**Checkpoint**: Stress mode produces data that fails Gate 1; T028–T029 tests pass;
`run_all.py --mode stress` completes and all three stress datasets are generated.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Statistical verification, CLI hardening, and end-to-end quickstart validation.

- [X] T032 [P] Fill `synthetic/notebooks/verify_synthetic_realism.ipynb` — add all vertical-specific checks: pet Pareto (top-20% revenue = 65–75% GMV), moda seasonality (November 1.4× average), SaaS usage-churn correlation (r > 0.55), churn rate within ±2% of target, reorder cycle mean within ±3 days of config values
- [ ] T033 [P] Add proxy AUC check to `verify_synthetic_realism.ipynb` — train `LogisticRegression` on RFM features of pet case in holdout; assert AUC between 0.65 and 0.85 (generation-time proxy check, not the full lightgbm model)
- [X] T034 [P] Add Pareto assertion test to `tests/synthetic/test_statistical_properties.py` — assert top-20% customers by GMV account for 65–75% of total GMV in pet and moda cases
- [ ] T035 [P] Add CLI argument validation to all generators — invalid `--mode`, non-integer `--seed`, non-existent `--config`, `--n-customers < 200` MUST print descriptive error to stderr and exit with code 1
- [ ] T036 Run `quickstart.md` end-to-end validation — execute every command block in `specs/001-synthetic-data-generator/quickstart.md`; verify actual row counts match ±10% of documented targets; update quickstart if actual elapsed time differs from documented estimate

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately; all T001–T009 tasks can run in parallel
- **Foundational (Phase 2)**: Depends on Phase 1 completion — BLOCKS all user stories
- **User Stories (Phases 3–5)**: All depend on Foundational completion
  - Phase 3 (US1): No dependency on US2 or US3
  - Phase 4 (US2): Depends on Phase 3 completion (injects into existing generators)
  - Phase 5 (US3): Depends on Phase 3 completion (extends run_all.py)
  - Phases 4 and 5 can proceed in parallel once Phase 3 is complete
- **Polish (Phase 6)**: Depends on all user story phases completing

### Within Phase 3 (Critical Path)

```
Tests (T013–T016) written first → FAIL
  ↓
T017 [P] pet_generator.py ──┐
T018 [P] moda_generator.py ─┼──► T020 run_all.py
T019 [P] saas_generator.py ─┘
  ↓
Tests pass → Checkpoint
```

### Within Phase 4

```
Tests (T021–T023) written first → FAIL
  ↓
T024 [P] pet injections ──┐
T025 [P] moda injections ─┼──► T027 validate injected_issues.json
T026 [P] saas injections ─┘
  ↓
Tests pass → Checkpoint
```

---

## Parallel Opportunities

### Phase 1 — Full parallelism after T001–T002

```
Run together after T001 and T002:
  T003  global_params.yaml
  T004  pet_params.yaml
  T005  moda_params.yaml
  T006  saas_params.yaml
  T007  pet_customer_profiles.yaml
  T008  moda_customer_profiles.yaml
  T009  saas_account_profiles.yaml
```

### Phase 3 — Tests then generators in parallel

```
Run tests first (all parallel):
  T013  test_pet_generator.py
  T014  test_moda_generator.py
  T015  test_saas_generator.py
  T016  test_statistical_properties.py (reproducibility)

Then run generators in parallel:
  T017  pet_generator.py
  T018  moda_generator.py
  T019  saas_generator.py

Then T020 run_all.py (depends on T017, T018, T019)
```

### Phase 4 — Tests then injectors in parallel

```
Run tests first (all parallel):
  T021  injection rate test (pet)
  T022  issue discovery test (pet)
  T023  SaaS injection test

Then run injectors in parallel:
  T024  pet injections
  T025  moda injections
  T026  saas injections

Then T027 validate injected_issues.json schema
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (all YAML configs and profiles)
2. Complete Phase 2: Foundational (base_generator.py + validate_synthetic.py)
3. Write T013–T016 tests — verify they FAIL
4. Complete Phase 3: US1 — pet, moda, SaaS generators + run_all.py
5. **STOP and VALIDATE**: `python synthetic/run_all.py --mode demo --seed 42` + all T013–T016 tests pass
6. Proceed to US2 and US3

### Incremental Delivery

1. Setup + Foundational → foundation ready
2. US1 → demo datasets working → pipeline can be tested end-to-end
3. US2 → issue injection working → DIAG-001 has real findings to detect
4. US3 → stress mode working → QA gate blocking can be validated
5. Polish → statistical verification complete → generator is production-ready

---

## Notes

- [P] tasks = different files, no dependencies — safe to run in parallel
- [US?] label maps task to specific user story for traceability
- Tests MUST be written and confirmed FAILING before implementation in each phase
- Commit after each phase checkpoint, not after individual tasks
- The `cases/` directory structure must exist before `run_all.py` is run (see quickstart.md)
- Never import scikit-learn, lightgbm, or any ML library in the generator code
- The proxy AUC check in verify_synthetic_realism.ipynb uses `LogisticRegression` from
  scikit-learn for generation-time validation only — it is not part of the generator itself
