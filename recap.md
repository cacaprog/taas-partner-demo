# Session Recap — Conectivo TaaS Demo Platform
**Date:** 2026-05-28 | **Branch state:** Two branches in progress
**Working directory:** `/home/cairo/taas-partner-demo/demo`

---

## Goals

Build the full internal execution platform for Cairo Cananéa's Design Partner program:

1. **Feature 001** (`001-synthetic-data-generator`): Synthetic data generators for 3 mini-cases (Pet, Moda, SaaS) — **COMPLETE and committed**
2. **Feature 002** (`002-mvp-case-execution`): Internal platform to run DIAG-001, RETEN-001, AQUIS-001/002, EXPAN-001 with 4 QA gates, case state tracking, and learning records — **IN PROGRESS, US1 complete**

Both features share the Spec Kit workflow: constitution → specify → plan → tasks → implement.

---

## Architecture Rules Established

### Constitution (`.specify/memory/constitution.md` v1.0.0)

Six non-negotiable principles:
- **P1 — Spec-First**: No code before interface contract is documented and approved
- **P2 — Case Isolation**: `cases/{case-id}/` is self-contained; no cross-case data or imports
- **P3 — Traceability**: Every gate run → `qa/gate{N}_report.json`; no unstructured notes
- **P4 — Deliverable Separation**: Only `outputs/` contains client-facing artifacts; notebooks/src are internal
- **P5 — Computational QA**: 4 coded gates with explicit numeric thresholds; no manual visual checks
- **P6 — Feedback Loop**: `learning_record.md` required before CASE_CLOSED

### QA Gates (thresholds are blocking unless noted)
| Gate | Trigger | Hard block |
|------|---------|-----------|
| Gate 1 | Before DIAG-001 | history < 12 months; critical schema errors |
| Gate 2 | Before model training | feature correlation > 0.95 with target |
| Gate 3 | Before score file | AUC-ROC < 0.70 |
| Gate 4 | Before handoff | score file coverage < 95%; missing report sections |

### Stack
- Python 3.11+, pandas, lightgbm, scikit-learn, feature-engine, joblib, pandera, plotly, pyyaml, pandoc
- Parquet for processed data; CSV for raw inputs and score files; JSON for QA reports; YAML for tracker
- `numpy.random.default_rng(seed)` + `Faker.seed(seed)` for reproducibility everywhere
- `random_state=42` for all model training

---

## Completed Steps

### Feature 001 — Synthetic Data Generator ✅ DONE
**Branch:** `001-synthetic-data-generator` (committed: `ead1c9f`)

- Constitution v1.0.0 created from mvp-spec.md + synthetic-data-spec.md
- Spec, plan, data-model, contracts, tasks all written under `specs/001-synthetic-data-generator/`
- **All code implemented and tested:**
  - `synthetic/generators/base_generator.py` — abstract base with deterministic UUID + issue injection
  - `synthetic/generators/pet_generator.py` — 5000-customer pet e-commerce generator
  - `synthetic/generators/moda_generator.py` — moda generator with seasonality
  - `synthetic/generators/saas_generator.py` — 280-account SaaS + 1800-lead generator
  - `synthetic/validators/validate_synthetic.py` — schema + issue detection validator
  - `synthetic/run_all.py` — orchestrator (demo/dev/stress modes)
  - Config YAMLs for all 3 verticals + profile YAMLs for all customer archetypes
  - `synthetic/notebooks/verify_synthetic_realism.ipynb`
- **37/37 tests pass** in `tests/synthetic/`
- `python synthetic/run_all.py --mode demo --seed 42` → completes in ~7s, all 3 cases validated

### Feature 002 — MVP Case Execution Platform 🔄 IN PROGRESS
**Branch:** `002-mvp-case-execution` (committed: `2ba6c45`)

#### Spec Kit artifacts (all complete):
- `specs/002-mvp-case-execution/spec.md` — 4 user stories (DIAG-001, main tasks, tracker, learning records)
- `specs/002-mvp-case-execution/plan.md` — technical decisions locked
- `specs/002-mvp-case-execution/data-model.md` — Case, Task, Alert, GateReport, ScoreFile, LearningRecord entities
- `specs/002-mvp-case-execution/contracts/cli-contracts.md` — all CLI interfaces documented
- `specs/002-mvp-case-execution/tasks.md` — 40 tasks across 7 phases

#### Phases 1–2 (setup + foundational) — DONE:
- `tracker/cases.yaml` — all 3 cases in ONBOARDING state
- `tracker/learnings.md`
- `shared/templates/{diag_report,reten_playbook,learning_record}_template.md`
- `shared/benchmarks/task_benchmarks.json`
- `shared/schemas/ecomm_orders.py` — pandera schemas for orders + ESP events
- `shared/schemas/saas_accounts.py` — pandera schemas for accounts, usage, leads
- `scripts/new-case.sh` — bootstraps case directory structure
- `scripts/check-prerequisites.sh`

#### Phase 3 — US1 DIAG-001 + Gate 1 — DONE:
- `shared/validators/gate1.py` — 5 checks: schema, customer_id fill rate, history months, duplicates, negative GMV
- `scripts/validate-inputs.py` — CLI for Gate 1
- `shared/pipeline/diag001.py` — full DIAG-001 pipeline (gate1 → standardize → quality metrics → report → PDF)
- `cases/dp-{pet,moda,saas}-001/src/run_diag001.py` — case-specific runners
- `scripts/quality-gate.py` — generic gate CLI dispatcher
- **16/16 US1 tests pass** in `tests/mvp/test_gate1.py` + `test_schemas.py`
- **End-to-end validated**: DIAG-001 runs on synthetic pet data → `outputs/DIAG-001-report.md` + `scorecard.json`

#### Phases 4–6 — STARTED (tests written, implementations pending):
- `shared/validators/gate2.py` — feature quality gate (implemented)
- `shared/validators/gate3.py` — model performance gate (implemented)
- `shared/validators/gate4.py` — output completeness gate (implemented)
- `tests/mvp/test_gate2.py`, `test_gate3.py`, `test_gate4.py` — written, NOT YET RUN

#### NOT YET IMPLEMENTED (remaining tasks):
- `shared/pipeline/reten001.py` — RETEN-001 churn scoring pipeline (T025)
- `cases/*/src/run_reten001.py` — case runners (T026)
- `shared/pipeline/aquis002.py` — Pet cohort analysis (T027)
- `shared/pipeline/aquis001.py` — SaaS lead scoring (T028)
- `shared/pipeline/expan001.py` — Moda LTV segmentation (T029)
- `cases/*/src/run_{aquis002,expan001,aquis001}.py` — case runners (T030-T032)
- `scripts/update-tracker.py` — case state + alert evaluation (T034)
- `cases/*/feedback/learning_record.md` — pre-populated templates (T037)
- Learning record guard in update-tracker.py (T036)
- End-to-end integration test on all 3 cases (T039)
- Tracker tests `tests/mvp/test_tracker.py` (T033)

---

## Current Directory State

```
/home/cairo/taas-partner-demo/demo/
├── .specify/
│   ├── memory/constitution.md         ← v1.0.0
│   ├── feature.json                   ← points to specs/002-mvp-case-execution
│   └── extensions.yml                 ← git hooks config
├── cases/
│   ├── dp-pet-001/
│   │   ├── data/raw/                  ← synthetic data (gitignored)
│   │   ├── data/interim/orders_std.parquet  ← from DIAG-001 run
│   │   ├── outputs/DIAG-001-report.md ← generated!
│   │   ├── outputs/scorecard.json     ← generated!
│   │   ├── qa/gate1_report.json       ← PASSED_WITH_WARNINGS
│   │   ├── qa/quality_report.json
│   │   └── src/run_diag001.py
│   ├── dp-moda-001/src/run_diag001.py
│   └── dp-saas-001/src/run_diag001.py
├── shared/
│   ├── schemas/ecomm_orders.py        ← pandera schemas
│   ├── schemas/saas_accounts.py
│   ├── validators/gate1.py            ← ✅ implemented + tested
│   ├── validators/gate2.py            ← ✅ implemented (tests pending run)
│   ├── validators/gate3.py            ← ✅ implemented (tests pending run)
│   ├── validators/gate4.py            ← ✅ implemented (tests pending run)
│   ├── pipeline/diag001.py            ← ✅ implemented + end-to-end validated
│   ├── pipeline/reten001.py           ← ❌ NOT YET
│   ├── pipeline/aquis001.py           ← ❌ NOT YET
│   ├── pipeline/aquis002.py           ← ❌ NOT YET
│   ├── pipeline/expan001.py           ← ❌ NOT YET
│   ├── templates/                     ← ✅ all 3 templates
│   └── benchmarks/task_benchmarks.json
├── scripts/
│   ├── new-case.sh                    ← ✅
│   ├── validate-inputs.py             ← ✅
│   ├── quality-gate.py                ← ✅
│   ├── check-prerequisites.sh         ← ✅
│   └── update-tracker.py             ← ❌ NOT YET
├── specs/
│   ├── 001-synthetic-data-generator/  ← ✅ COMPLETE
│   └── 002-mvp-case-execution/        ← 🔄 IN PROGRESS
│       └── tasks.md                   ← T001-T018 done; T019-T040 pending
├── synthetic/                         ← ✅ COMPLETE
├── tests/
│   ├── synthetic/                     ← 37/37 passing
│   └── mvp/
│       ├── test_gate1.py              ← ✅ 10/10 passing
│       ├── test_schemas.py            ← ✅ 6/6 passing
│       ├── test_gate2.py              ← written, not run yet
│       ├── test_gate3.py              ← written, not run yet
│       ├── test_gate4.py              ← written, not run yet
│       └── test_tracker.py            ← ❌ NOT YET WRITTEN
├── tracker/
│   ├── cases.yaml                     ← all 3 cases, ONBOARDING
│   └── learnings.md
├── .venv/                             ← Python 3.13 venv with all deps
├── requirements.txt
└── .gitignore
```

### Git branches
- `master` — initial commit only
- `001-synthetic-data-generator` — COMPLETE (`ead1c9f`)
- `002-mvp-case-execution` — IN PROGRESS (`2ba6c45`)

---

## Immediate Next Steps

To continue implementing Feature 002, pick up at **T019 (run gate2/gate3/gate4 tests)**:

### Next session entry point

```bash
cd /home/cairo/taas-partner-demo/demo
source .venv/bin/activate
export PYTHONPATH=/home/cairo/taas-partner-demo/demo
export DISABLE_PANDERA_IMPORT_WARNING=True

# Verify where we left off
python -m pytest tests/mvp/ -q --tb=short
```

### Tasks remaining (in order)

**Verify Phase 4 gates work (T019-T024 already written/implemented):**
```bash
python -m pytest tests/mvp/test_gate2.py tests/mvp/test_gate3.py tests/mvp/test_gate4.py -v
```

**T025 — Implement `shared/pipeline/reten001.py`:**
- RFM feature engineering → Gate 2 → LightGBM training → Gate 3 → score file → Plotly dashboard → win-back playbook → Gate 4
- Score file schema: `churn_scores.csv` with all required columns (see data-model.md §ScoreFile)

**T026 — Create case runners:**
- `cases/dp-pet-001/src/run_reten001.py` (calls `shared.pipeline.reten001.run('dp-pet-001', 'ecommerce-pet')`)
- Same pattern for moda and saas

**T027-T029 — Implement AQUIS-002, AQUIS-001, EXPAN-001 pipelines (parallel, different files)**

**T030-T032 — Create case-specific runners for each (parallel)**

**T033 — Write `tests/mvp/test_tracker.py`** (before implementing update-tracker.py)

**T034 — Implement `scripts/update-tracker.py`:**
- Reads tracker/cases.yaml; validates state transitions; evaluates 5 alert rules; writes atomically
- CLI: `--case-id`, `--task-id`, `--set-status`, `--set-delivered`, `--clear-alert`

**T035 — Update tracker/cases.yaml with real deadlines and task lists**

**T036 — Add CASE_CLOSED guard to update-tracker.py** (blocks if learning_record.md missing)

**T037 — Create pre-populated learning_record.md** for all 3 cases

**T038-T040 — Polish:** .gitignore check, end-to-end integration test, quickstart validation

---

## Key Commands Reference

```bash
# Generate synthetic data
python synthetic/run_all.py --mode demo --seed 42

# Run Gate 1 on pet
python scripts/validate-inputs.py --case-id dp-pet-001

# Run DIAG-001 pipeline
cd cases/dp-pet-001 && python src/run_diag001.py && cd -

# Run all tests
python -m pytest tests/ -q

# Check tracker
python scripts/update-tracker.py  # (not yet implemented)
```

---

## Known Issues / Gotchas

1. `pandoc` is not installed on this machine — PDF generation is skipped with a warning (markdown report still generated)
2. `DISABLE_PANDERA_IMPORT_WARNING=True` needed to suppress verbose pandera FutureWarning
3. `pyarrow` had to be installed separately (`uv pip install pyarrow`)
4. Case directories already existed from Feature 001 (synthetic data) — `new-case.sh` has a guard that errors on existing directories; `mkdir -p` was used instead
5. The RETEN-001 pipeline needs `feature-engine` for RFM features — already in requirements
6. LightGBM model training on full 5000-customer synthetic dataset should produce AUC 0.72–0.82 (within spec)
