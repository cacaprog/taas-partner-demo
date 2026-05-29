---
description: "Task list for MVP internal case execution platform"
---

# Tasks: MVP Internal Case Execution Platform

**Input**: Design documents from `specs/002-mvp-case-execution/`

**Prerequisites**: plan.md ✅, spec.md ✅, data-model.md ✅, contracts/cli-contracts.md ✅,
research.md ✅, quickstart.md ✅

**Tech stack**: Python 3.11+, pandas, lightgbm, scikit-learn, feature-engine, joblib,
pandera, plotly, matplotlib, pyyaml, pandoc (system), pytest

**Tests**: Included for all QA gates (US1–US3) — gate logic is the core quality
assurance mechanism and must be independently verifiable.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[US?]**: Which user story this task belongs to
- All paths are relative to repository root

---

## Phase 1: Setup

**Purpose**: Bootstrap the platform directory structure, initial tracker state, and
shared templates. No Python logic yet — just the file system and config files.

- [ ] T001 Create `shared/{schemas,validators,pipeline,templates,benchmarks}/` directory tree and `tests/mvp/` with `__init__.py` files
- [ ] T002 [P] Create `tracker/cases.yaml` with all 3 cases in ONBOARDING status — full schema per contracts/cli-contracts.md §cases.yaml (includes tasks, payment steps, alerts: [], notes: "")
- [ ] T003 [P] Create `tracker/learnings.md` with header sections: `# Consolidated Learnings` + one subsection per case ID (empty initially)
- [ ] T004 [P] Create `shared/templates/diag_report_template.md` — sections: Data Stack Evaluated, Quality by Source (OK/RISK/BLOQUEIO per source), Critical Gaps, Recommendations, Viability Decision
- [ ] T005 [P] Create `shared/templates/reten_playbook_template.md` — sections: Overview, Segment Definitions (low/medium/high/critical), Win-Back Strategy per Segment (timing, channel, message, offer), Success Metrics
- [ ] T006 [P] Create `shared/templates/learning_record_template.md` — all 5 required sections: data problems, model performance table, timeline deviations, client feedback synthesis, catalog update recommendations
- [ ] T007 [P] Create `shared/benchmarks/task_benchmarks.json` — initial structure with empty benchmark arrays per task type (DIAG-001, RETEN-001, AQUIS-001, AQUIS-002, EXPAN-001)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared schemas and bootstrap scripts that every user story depends on.
MUST be complete before any user story phase begins.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [ ] T008 Implement `shared/schemas/ecomm_orders.py` — pandera DataFrameSchemas: `ORDERS_SCHEMA` (required columns, nullable rules, GMV > 0 check, status enum) and `ESP_EVENTS_SCHEMA` (required columns, event_type enum); include `ORDERS_THRESHOLDS` and `ESP_THRESHOLDS` dicts with numeric threshold values from data-model.md
- [ ] T009 [P] Implement `shared/schemas/saas_accounts.py` — pandera DataFrameSchemas: `ACCOUNTS_SCHEMA` (required columns, MRR > 0, status enum, renewal_date nullable), `PRODUCT_USAGE_SCHEMA` (required columns, non-negative counts), `LEADS_SCHEMA` (required columns, converted bool); include `ACCOUNTS_THRESHOLDS` dict
- [ ] T010 Implement `scripts/new-case.sh` — creates full directory tree per data-model.md §Filesystem Layout: `spec/`, `data/{raw,interim,processed}/`, `notebooks/`, `src/`, `models/`, `outputs/`, `qa/`, `feedback/`; copies task-spec templates into `spec/`; prints `[OK] Case {case-id} bootstrapped`; errors if case-id missing or directory already exists
- [ ] T011 [P] Update `scripts/check-prerequisites.sh` — add checks for: pandoc, lightgbm, plotly, scikit-learn, feature_engine, joblib, polars; format each as `[OK] {dependency}` or `[MISSING] {dependency}: pip install {package}`; exit 1 if any MISSING

**Checkpoint**: Schemas declared, bootstrap script ready — user story phases can begin in parallel.

---

## Phase 3: User Story 1 — Validate Client Data and Deliver DIAG-001 Report (Priority: P1) 🎯 MVP

**Goal**: Given raw CSV files in `cases/{case-id}/data/raw/`, run Gate 1 validation and
produce a Data Readiness Report that Cairo can deliver to the client.

**Independent Test**: After generating synthetic data (`python synthetic/run_all.py --mode demo --seed 42`),
run `python scripts/validate-inputs.py --case-id dp-pet-001` → exit code 0, gate1_report.json exists
with `status: PASSED_WITH_WARNINGS`. Then `cd cases/dp-pet-001 && python src/run_diag001.py` →
`outputs/DIAG-001-report.md` exists with all required sections.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementing T016–T020**

- [ ] T012 [P] [US1] Gate 1 schema check tests in `tests/mvp/test_gate1.py` — test `check_schema_compliance()` rejects DataFrames missing required columns; test `check_customer_id_fill_rate()` passes at 72% and fails below 60%; test `check_history_months()` blocks at < 12 months and passes at ≥ 18 months; test `check_duplicate_order_ids()` flags duplicates; test `check_negative_gmv()` flags negative values
- [ ] T013 [P] [US1] pandera schema tests in `tests/mvp/test_schemas.py` — test `ORDERS_SCHEMA` rejects DataFrame with missing `order_id`, negative `gmv`, invalid `order_status`; test `ESP_EVENTS_SCHEMA` rejects invalid `event_type`; test `ACCOUNTS_SCHEMA` rejects negative `mrr`

### Implementation for User Story 1

- [ ] T014 [US1] Implement `shared/validators/gate1.py` — five functions: `check_schema_compliance(df, schema)`, `check_customer_id_fill_rate(df)` (threshold 0.60, alert at < 1.0), `check_history_months(df, date_col, min_months=18, hard_block_months=12)`, `check_duplicate_order_ids(df)`, `check_negative_gmv(df)`; top-level `run_gate1(case_id, data_dir) -> dict` writes `qa/gate1_report.json` and returns report dict; exit logic: BLOCKED if hard block triggered, PASSED_WITH_WARNINGS if alerts only
- [ ] T015 [US1] Implement `scripts/validate-inputs.py` — CLI per contracts/cli-contracts.md: `--case-id` arg, calls `shared.validators.gate1.run_gate1()`, prints JSON to stdout, exits 2 on BLOCKED
- [ ] T016 [US1] Implement `shared/pipeline/diag001.py` — `run(case_id, vertical)`: (1) load raw CSVs using vertical-appropriate schemas, (2) call gate1, abort if BLOCKED, (3) standardize columns → `data/interim/orders_std.parquet`, (4) compute quality metrics → `qa/quality_report.json`, (5) render `shared/templates/diag_report_template.md` with metrics → `outputs/DIAG-001-report.md`, (6) compile PDF via `pandoc outputs/DIAG-001-report.md -o outputs/DIAG-001-report.pdf`, (7) write `outputs/scorecard.json`
- [ ] T017 [P] [US1] Create `cases/dp-pet-001/src/run_diag001.py`, `cases/dp-moda-001/src/run_diag001.py`, `cases/dp-saas-001/src/run_diag001.py` — each is a 10-line script calling `shared.pipeline.diag001.run(case_id='dp-{}-001', vertical='{vertical}')` with the correct vertical string
- [ ] T018 [P] [US1] Implement `scripts/quality-gate.py` — generic gate runner CLI: `--case-id`, `--gate {1|2|3|4}`, `--task-id`; dispatches to the correct `shared/validators/gate{N}.py` function; writes the gate report JSON; exits 2 on BLOCKED

**Checkpoint**: `python scripts/validate-inputs.py --case-id dp-pet-001` exits 0 on synthetic data;
`cd cases/dp-pet-001 && python src/run_diag001.py` produces report and scorecard; T012–T013 tests pass.

---

## Phase 4: User Story 2 — Execute Analytical Tasks and Generate Client Deliverables (Priority: P2)

**Goal**: After DIAG-001 is approved, run the vertical-specific main tasks (RETEN-001,
AQUIS-001/002, EXPAN-001), pass Gates 2–4, and produce score files, dashboards, and reports.

**Independent Test**: `cd cases/dp-pet-001 && python src/run_reten001.py` produces
`outputs/churn_scores.csv` (≥ 95% coverage of active customers), `outputs/dashboard_churn.html`
(renders in browser), `outputs/win_back_playbook.md` (≥ 3 segments); `qa/gate3_report.json`
shows `status: PASSED` with AUC ≥ 0.70.

### Tests for User Story 2

> **NOTE: Write these tests FIRST, ensure they FAIL before implementing T024–T037**

- [ ] T019 [P] [US2] Gate 2 tests in `tests/mvp/test_gate2.py` — test `check_missing_rate()` alerts above 20%; test `check_leakage()` blocks features with correlation > 0.95 to target; test `check_psi()` alerts at PSI > 0.2; test `check_churn_volume()` alerts if < 100 churn events
- [ ] T020 [P] [US2] Gate 3 tests in `tests/mvp/test_gate3.py` — test `check_auc_roc()` blocks below 0.70, passes above; test `check_precision_top20()` alerts below 0.55; test `check_ks_statistic()` alerts below 0.25; test `check_lift_decile1()` alerts below 2.0
- [ ] T021 [P] [US2] Gate 4 tests in `tests/mvp/test_gate4.py` — test `check_score_file_schema()` fails on missing required columns; test `check_customer_coverage()` blocks below 95%; test `check_report_sections()` blocks if any required section is missing

### Implementation for User Story 2

- [ ] T022 [US2] Implement `shared/validators/gate2.py` — four functions: `check_missing_rate(df)`, `check_leakage(df, target_col)`, `check_psi(df_train, df_infer)`, `check_churn_volume(df, churn_col)`; top-level `run_gate2(case_id, task_id, features_parquet) -> dict` writes `qa/gate2_report.json`
- [ ] T023 [US2] Implement `shared/validators/gate3.py` — five check functions using `sklearn.metrics`; top-level `run_gate3(case_id, task_id, metrics_json_path) -> dict` writes `qa/gate3_report.json`; AUC < 0.70 is a BLOCKING check; all others are warnings
- [ ] T024 [US2] Implement `shared/validators/gate4.py` — four check functions: schema compliance against vertical score file schema, `check_customer_coverage(score_df, active_customers_df)` (≥ 95%), `check_report_sections(report_md_path, required_sections)`, dashboard smoke test (check HTML file exists and is non-empty); top-level `run_gate4(case_id, task_id) -> dict` writes `qa/gate4_report.json`
- [ ] T025 [US2] Implement `shared/pipeline/reten001.py` — `run(case_id, vertical)`: (1) load `interim/orders_std.parquet` + `esp_events_std.parquet`, (2) build RFM features using `feature-engine` → `processed/rfm_features.parquet`, (3) build engagement features → `processed/engagement_features.parquet`, (4) merge → `processed/model_features.parquet`, (5) run gate2, (6) train LightGBM churn model with `random_state=42` → `models/churn_model_v1.pkl` + `models/metrics.json`, (7) run gate3 (AUC must be ≥ 0.70), (8) generate `outputs/churn_scores.csv` with vertical-specific columns, (9) build Plotly dashboard → `outputs/dashboard_churn.html`, (10) render win-back playbook from template → `outputs/win_back_playbook.md` + PDF, (11) run gate4, (12) write model card → `qa/model_card.md`
- [ ] T026 [P] [US2] Create `cases/dp-pet-001/src/run_reten001.py`, `cases/dp-moda-001/src/run_reten001.py`, `cases/dp-saas-001/src/run_reten001.py` — each calls `shared.pipeline.reten001.run(case_id, vertical)` with the correct params; SaaS run additionally sets `score_schema='saas'`
- [ ] T027 [P] [US2] Implement `shared/pipeline/aquis002.py` — Pet cohort analysis: (1) load `interim/orders_std.parquet` with `channel_source`, (2) build cohort table by channel at D30/D90/D180/D365 → `processed/cohort_by_channel.parquet`, (3) compute LTV by channel → `processed/ltv_channel.parquet`, (4) compute payback per channel, (5) rank channels by LTV × quality score, (6) generate Plotly cohort dashboard → `outputs/cohort_dashboard.html`, (7) write `outputs/channel_ranking.csv`, (8) render budget memo → `outputs/budget_reallocation_memo.md` + PDF
- [ ] T028 [P] [US2] Implement `shared/pipeline/aquis001.py` — SaaS lead scoring: (1) load `raw/leads.csv` + `raw/product_usage.csv`, (2) validate schemas, (3) build lead features (demo_requested, trial, pricing_visits, email_clicks, company_size_fit), (4) train LightGBM classifier → `models/lead_score_v1.pkl` + metrics, (5) run gate3, (6) generate `outputs/lead_scores.csv` with `priority_tier` assignment (hot/warm/nurture/suppress based on score quartiles), (7) build Plotly SDR prioritization dashboard, (8) render scoring report → PDF
- [ ] T029 [P] [US2] Implement `shared/pipeline/expan001.py` — Moda LTV + segmentation: (1) load `interim/orders_std.parquet` + `esp_events_std.parquet`, (2) compute RFM → 7 named segments (champion/loyal/potential/new/at_risk/hibernating/lost), (3) project LTV at 12 and 24 months using cohort-based projection, (4) profile high-value segment (channel, category, email behavior), (5) run gate4, (6) generate `outputs/segments_score_file.csv`, (7) build segmentation dashboard → HTML, (8) render LTV report → PDF
- [ ] T030 [P] [US2] Create `cases/dp-pet-001/src/run_aquis002.py` calling `shared.pipeline.aquis002.run('dp-pet-001')`
- [ ] T031 [P] [US2] Create `cases/dp-moda-001/src/run_expan001.py` calling `shared.pipeline.expan001.run('dp-moda-001')`
- [ ] T032 [P] [US2] Create `cases/dp-saas-001/src/run_aquis001.py` calling `shared.pipeline.aquis001.run('dp-saas-001')`

**Checkpoint**: All main task pipelines run end-to-end on synthetic data; Gates 2–4 pass;
score files pass schema validation; T019–T021 tests pass.

---

## Phase 5: User Story 3 — Track Case State and Receive Automated Alerts (Priority: P3)

**Goal**: `tracker/cases.yaml` always reflects current case/task state; alert rules fire
automatically when conditions are met; Cairo can update state via CLI.

**Independent Test**: Run `python scripts/update-tracker.py` → output shows any active
alerts. After manually setting DIAG-001 `status: delivered` in cases.yaml and re-running
the tracker, a `KICKOFF_TRIGGER` alert appears in the case's alerts list.

### Tests for User Story 3

> **NOTE: Write these tests FIRST, ensure they FAIL before implementing T034–T035**

- [ ] T033 [US3] Implement `tests/mvp/test_tracker.py` — test each of the 5 alert rule functions independently: `DATA_DELAY` fires when data not received by D+2; `DEADLINE_RISK` fires when task deadline ≤ 2 business days away with no delivery; `KICKOFF_TRIGGER` fires on DIAG-001 delivered; `HANDOFF_TRIGGER` fires when all non-DIAG tasks delivered; `QA_FAILED` fires when gate report has BLOCKED status; test state machine rejects invalid transitions

### Implementation for User Story 3

- [ ] T034 [US3] Implement `scripts/update-tracker.py` — reads `tracker/cases.yaml`; implements state machine transition validation (rejects invalid transitions); implements all 5 alert rule functions; supports `--case-id`, `--task-id`, `--set-status`, `--set-delivered`, `--clear-alert` CLI flags; always re-evaluates all alert rules after any update; writes `tracker/cases.yaml` atomically (write to temp file, then rename); prints `[ALERT]`, `[CLEARED]`, `[UPDATED]` lines to stdout
- [ ] T035 [P] [US3] Update `tracker/cases.yaml` to reflect the real starting state of all 3 Design Partner cases — correct deadlines, task lists per vertical (per data-model.md §Task-to-vertical mapping), payment amounts from mvp-spec.md Table 0

**Checkpoint**: `python scripts/update-tracker.py` evaluates all cases; state transitions
are validated; T033 tests pass.

---

## Phase 6: User Story 4 — Capture and Consolidate Case Learnings (Priority: P4)

**Goal**: Every closed case has a complete Learning Record; `tracker/learnings.md`
consolidates findings; the `update-tracker.py` enforces the record exists before closing.

**Independent Test**: Attempt `python scripts/update-tracker.py --case-id dp-pet-001 --set-status CASE_CLOSED`
without a learning record → command exits with error "CASE_CLOSED requires completed learning_record.md".
After creating a filled record, the same command succeeds.

- [ ] T036 [US4] Add `--close-case` guard to `scripts/update-tracker.py` — before allowing CASE_CLOSED transition, check that `cases/{case_id}/feedback/learning_record.md` exists, is > 500 bytes (not an empty template), and contains the string "## 5." (catalog updates section present); if check fails, exit 1 with descriptive message (depends on T034)
- [ ] T037 [P] [US4] Create `cases/dp-pet-001/feedback/learning_record.md`, `cases/dp-moda-001/feedback/learning_record.md`, `cases/dp-saas-001/feedback/learning_record.md` — pre-populated from `shared/templates/learning_record_template.md` with case-specific headers (case_id, task list) but empty content sections (to be filled after real execution)

**Checkpoint**: Closing a case without a learning record is blocked; T036 guard passes;
template records exist for all 3 cases.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: End-to-end integration, gitignore accuracy, and quickstart validation.

- [ ] T038 Update `.gitignore` — add patterns: `cases/*/data/raw/`, `cases/*/data/interim/`, `cases/*/data/processed/`, `cases/*/models/`, `cases/*/notebooks/.ipynb_checkpoints/` (patterns not already present from `001-synthetic-data-generator`)
- [ ] T039 [P] Run end-to-end integration test on pet case — `python synthetic/run_all.py --mode demo --seed 42`, then `python scripts/validate-inputs.py --case-id dp-pet-001`, then `cd cases/dp-pet-001 && python src/run_diag001.py` → verify all 3 output files exist; document any timing data in `shared/benchmarks/task_benchmarks.json`
- [ ] T040 [P] Verify `quickstart.md` commands all execute as documented — each bash code block should produce the expected output; update timing estimates if they differ from documented values

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately; T002–T007 all parallel after T001
- **Foundational (Phase 2)**: Depends on Phase 1 — BLOCKS all user stories
- **US1 (Phase 3)**: Depends on Foundational completion
- **US2 (Phase 4)**: Depends on US1 completion (needs DIAG-001 pipeline + Gate 1 + interim parquet files)
- **US3 (Phase 5)**: Can start after Foundational completion (independent of US1/US2)
- **US4 (Phase 6)**: Depends on US3 T034 (`update-tracker.py` must exist for guard logic)
- **Polish (Phase 7)**: Depends on US1–US4 completion

### Within Phase 3 (US1)

```
Tests (T012–T013) written and FAIL
  ↓
T014 gate1.py → T015 validate-inputs.py → T016 diag001.py → T017 run_diag001.py (×3)
T018 quality-gate.py (parallel with T016)
  ↓
Tests pass → Checkpoint
```

### Within Phase 4 (US2)

```
Tests (T019–T021) written and FAIL
  ↓
T022 gate2.py [P]──┐
T023 gate3.py [P]──┤── all parallel (different files)
T024 gate4.py [P]──┘
  ↓
T025 reten001.py (depends on gates)
T026 run_reten001.py ×3 [P]  T027 aquis002.py [P]  T028 aquis001.py [P]  T029 expan001.py [P]
  ↓
T030 run_aquis002.py [P]  T031 run_expan001.py [P]  T032 run_aquis001.py [P]
  ↓
Tests pass → Checkpoint
```

---

## Parallel Opportunities

### Phase 1

```
T001 → then launch in parallel:
  T002  cases.yaml
  T003  learnings.md
  T004  diag_report_template.md
  T005  reten_playbook_template.md
  T006  learning_record_template.md
  T007  task_benchmarks.json
```

### Phase 4

```
Run tests first (all parallel):
  T019  test_gate2.py
  T020  test_gate3.py
  T021  test_gate4.py

Then run gate implementations (all parallel):
  T022  gate2.py
  T023  gate3.py
  T024  gate4.py

Then run pipeline modules (all parallel after gates):
  T025  reten001.py
  T027  aquis002.py
  T028  aquis001.py
  T029  expan001.py

Then run case-specific scripts (all parallel):
  T026  run_reten001.py ×3
  T030  run_aquis002.py
  T031  run_expan001.py
  T032  run_aquis001.py
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (schemas + new-case.sh)
3. Write T012–T013 tests — verify they FAIL
4. Complete Phase 3: US1 — Gate 1 + DIAG-001 pipeline
5. **STOP and VALIDATE**: Run on synthetic pet data; DIAG-001 report delivered; tests pass
6. Proceed to US2 (main tasks)

### Incremental Delivery

1. Setup + Foundational → schemas and bootstrap ready
2. US1 → DIAG-001 working on all 3 cases → first client deliverables possible
3. US2 → Main tasks working → score files and dashboards possible → second + third payments
4. US3 → Tracker + alerts → operational visibility
5. US4 → Learning record guard → program quality feedback captured
6. Polish → End-to-end validated

---

## Notes

- [P] tasks = different files, no shared-state dependencies — safe to parallelize
- [US?] label maps task to specific user story for traceability
- Run `scripts/new-case.sh {case-id}` before placing data in `data/raw/`
- `random_state=42` is mandatory for all model training (constitution P5 reproducibility)
- No model artifact or data file should ever be committed to git
- Tests for gate logic use in-memory DataFrames — no disk I/O required
- The synthetic data generator (`synthetic/run_all.py`) provides the integration test data
