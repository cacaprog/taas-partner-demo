# Implementation Plan: MVP Internal Case Execution Platform

**Branch**: `002-mvp-case-execution` | **Date**: 2026-05-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/002-mvp-case-execution/spec.md`

---

## Summary

Build Cairo's internal platform for executing the three Design Partner mini-cases
(DP-PET-001, DP-MODA-001, DP-SAAS-001) within the contracted 20-business-day window.
The platform consists of five modules: Case Runner (YAML-based state + alerts), Data
Layer (pandera schema validation + parquet ETL), QA Layer (4 computational gates),
Output Hub (score files + HTML dashboards + PDF reports), and Feedback Loop (structured
Learning Records). The synthetic data generator (`001-synthetic-data-generator`) already
exists and populates `data/raw/` for end-to-end testing.

---

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**:
- `pandas 2.x`, `polars` — DataFrame manipulation and ETL
- `scikit-learn` — baseline logistic regression, calibration, PSI calculation
- `lightgbm` — production churn and lead scoring models
- `feature-engine` — RFM feature engineering, imputation
- `joblib` — model serialization and reproducible re-runs
- `pandera 0.18.x` — schema validation at every ingestion point
- `plotly` — interactive HTML dashboard generation
- `matplotlib` — static figures for PDF reports
- `pyyaml` — `cases.yaml` read/write
- `pandoc` (system dependency) — Markdown → PDF compilation

**Storage**: Parquet (processed datasets), CSV (raw inputs and score files), JSON (QA
gate reports, metrics), YAML (tracker state), Markdown + PDF (reports and deliverables)

**Testing**: pytest (unit tests for gate logic and schema validators); integration
tests use synthetic data from `001-synthetic-data-generator`

**Target Platform**: Local developer machine (Linux/macOS); no cloud, no server, no
scheduled jobs at MVP

**Project Type**: CLI data pipeline scripts + structured file system

**Performance Goals**:
- Gate 1 (input validation): < 5 minutes per case
- DIAG-001 full pipeline: < 15 minutes per case
- RETEN-001 training + scoring (with LightGBM): < 45 minutes per case
- Score file generation: < 5 minutes after model training
- `tracker/cases.yaml` update + alert evaluation: < 10 seconds

**Constraints**:
- `data/raw/`, `data/interim/`, `data/processed/`, `models/` are gitignored — no client
  data ever committed
- No ML dependencies in the QA gate scripts (gates use only sklearn metrics)
- pandoc must be pre-installed as a system package
- All model training uses `random_state=42` for reproducibility

**Scale/Scope**: 3 cases × 3–5 tasks = ~12 pipeline executions; ~1–3 model training
runs per case over a 6-week period

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-checked after Phase 1 design.*

| Principle | Check | Status |
|-----------|-------|--------|
| **P1 — Spec-First** | Spec, data model, and CLI contracts documented before implementation | ✅ Pass |
| **P2 — Case Isolation** | Each case lives in `cases/{case-id}/`; shared code in `shared/` is read-only; `cases.yaml` namespaces all state by `case_id` | ✅ Pass |
| **P3 — Traceability** | Every gate run writes `qa/gate{N}_report.json`; every modeling decision recorded in `qa/model_card.md`; every QA bypass requires documented decision | ✅ Pass |
| **P4 — Deliverable Separation** | `notebooks/` and `src/` are internal; only `outputs/` contains client-facing artifacts with quality contracts; gate 4 explicitly guards this boundary | ✅ Pass |
| **P5 — Computational QA** | All 4 gates are Python scripts with explicit numeric thresholds; no subjective visual checks in the pipeline | ✅ Pass |
| **P6 — Feedback Loop** | LearningRecord is required before CASE_CLOSED; `tracker/learnings.md` consolidates across cases | ✅ Pass |

**No violations. No Complexity Tracking required.**

---

## Project Structure

### Documentation (this feature)

```text
specs/002-mvp-case-execution/
├── plan.md                    # This file
├── spec.md                    # Feature specification
├── research.md                # Technical decisions
├── data-model.md              # Entity definitions and filesystem layout
├── quickstart.md              # Operator usage guide
├── contracts/
│   └── cli-contracts.md       # CLI argument contracts and YAML schemas
├── checklists/
│   └── requirements.md        # Spec quality checklist (all passing)
└── tasks.md                   # Phase 2 output (/speckit-tasks — not yet created)
```

### Source Code (repository root)

```text
cases/
└── {dp-pet-001 | dp-moda-001 | dp-saas-001}/
    ├── spec/
    │   ├── task-spec-{TASK_ID}.md
    │   └── input-contract.md
    ├── data/{raw,interim,processed}/    # raw/ is gitignored
    ├── notebooks/
    ├── src/
    │   ├── run_diag001.py
    │   ├── run_reten001.py
    │   ├── run_aquis001.py              # SaaS only
    │   ├── run_aquis002.py              # Pet only
    │   └── run_expan001.py             # Moda only
    ├── models/
    ├── outputs/
    ├── qa/
    └── feedback/
        └── learning_record.md

shared/
├── schemas/
│   ├── ecomm_orders.py
│   └── saas_accounts.py
├── validators/
│   ├── gate1.py
│   ├── gate2.py
│   ├── gate3.py
│   └── gate4.py
├── templates/
│   ├── diag_report_template.md
│   ├── reten_playbook_template.md
│   └── learning_record_template.md
└── benchmarks/
    └── task_benchmarks.json

tracker/
├── cases.yaml
└── learnings.md

scripts/
├── new-case.sh
├── validate-inputs.py
├── quality-gate.py
├── update-tracker.py
└── check-prerequisites.sh

tests/
└── mvp/
    ├── test_gate1.py
    ├── test_gate2.py
    ├── test_gate3.py
    ├── test_gate4.py
    ├── test_tracker.py
    └── test_schemas.py
```

**Structure Decision**: Each case directory is a self-contained unit. Shared platform
code lives in `shared/` (read-only by case scripts). Cross-case coordination is
exclusively through `tracker/cases.yaml`. No case script imports from another case.

---

## Phase 0 Summary

All technical decisions resolved — see `research.md`. Key choices:

- Script-based pipeline (no Airflow/Prefect) — justified by 3-case, 6-week scope
- Logistic regression baseline + LightGBM production model for all scoring tasks
- Self-contained Plotly HTML for dashboards (not Looker Studio at MVP)
- pandoc for PDF report generation (system dependency)
- `cases.yaml` + Python updater script for state management (no database)

---

## Phase 1 Summary

Design artifacts complete:

| Artifact | Location | Status |
|----------|----------|--------|
| Data Model | `specs/002-mvp-case-execution/data-model.md` | ✅ Complete |
| CLI Contracts | `specs/002-mvp-case-execution/contracts/cli-contracts.md` | ✅ Complete |
| Quickstart | `specs/002-mvp-case-execution/quickstart.md` | ✅ Complete |

---

## Complexity Tracking

> No Constitution Check violations — this section is intentionally empty.
