# CLI Contracts: MVP Internal Case Execution Platform

**Branch**: `002-mvp-case-execution` | **Date**: 2026-05-28

All scripts are invoked from the repository root. Exit codes: `0` = success,
`1` = argument error, `2` = gate blocked or pipeline error.

---

## `scripts/new-case.sh` — Bootstrap Case Directory

```
usage: bash scripts/new-case.sh <case-id>

Bootstrap the full directory structure for a new case.

arguments:
  case-id    e.g., dp-pet-001 | dp-moda-001 | dp-saas-001

creates:
  cases/{case-id}/spec/
  cases/{case-id}/data/{raw,interim,processed}/
  cases/{case-id}/notebooks/
  cases/{case-id}/src/
  cases/{case-id}/models/
  cases/{case-id}/outputs/
  cases/{case-id}/qa/
  cases/{case-id}/feedback/

stdout:
  "[OK] Case {case-id} bootstrapped at cases/{case-id}/"

exit codes:
  0   Success
  1   case-id not provided or directory already exists
```

---

## `scripts/validate-inputs.py` — Run QA Gate 1

```
usage: python scripts/validate-inputs.py --case-id CASE_ID

Run input validation (Gate 1) against the raw data and input-contract for a case.

required:
  --case-id    {dp-pet-001 | dp-moda-001 | dp-saas-001}

reads:
  cases/{case-id}/data/raw/          CSV files
  cases/{case-id}/spec/input-contract.md

writes:
  cases/{case-id}/qa/gate1_report.json

stdout (JSON):
  {
    "case_id": "dp-pet-001",
    "gate": 1,
    "status": "PASSED | BLOCKED | PASSED_WITH_WARNINGS",
    "checks": [...],
    "blocking_issues": [...],
    "warnings": [...]
  }

exit codes:
  0   Gate PASSED (or PASSED_WITH_WARNINGS)
  2   Gate BLOCKED — pipeline should not continue
```

---

## `scripts/quality-gate.py` — Run Any QA Gate

```
usage: python scripts/quality-gate.py --case-id CASE_ID --gate N [--task-id TASK_ID]

Run a specific QA gate for a case.

required:
  --case-id    {dp-pet-001 | dp-moda-001 | dp-saas-001}
  --gate       {1 | 2 | 3 | 4}

optional:
  --task-id    Task being evaluated (required for gates 2, 3, 4)

reads (gate-dependent):
  Gate 1:  cases/{case-id}/data/raw/, spec/input-contract.md
  Gate 2:  cases/{case-id}/data/processed/model_features.parquet
  Gate 3:  cases/{case-id}/models/metrics.json
  Gate 4:  cases/{case-id}/outputs/ (score file, dashboard, report)

writes:
  cases/{case-id}/qa/gate{N}_report.json

exit codes:
  0   Gate PASSED or PASSED_WITH_WARNINGS
  2   Gate BLOCKED
```

---

## `scripts/update-tracker.py` — Update cases.yaml and Evaluate Alerts

```
usage: python scripts/update-tracker.py [--case-id CASE_ID] [--task-id TASK_ID]
                                         [--set-status STATUS] [--set-delivered]
                                         [--clear-alert ALERT_ID]

Update the state of a case or task and evaluate alert rules.

optional:
  --case-id       Target case (if omitted, evaluates all cases)
  --task-id       Target task within the case
  --set-status    New case status (validated against state machine)
  --set-delivered Mark a task as delivered (sets delivered_at to today)
  --clear-alert   Remove a specific alert by ID

always runs:
  Alert evaluation against all active cases in tracker/cases.yaml

writes:
  tracker/cases.yaml (updated in-place)

stdout:
  "[ALERT] {case_id}: {alert_type} — {message}"  (for each new alert)
  "[CLEARED] {case_id}: {alert_id}"               (for each cleared alert)
  "[UPDATED] {case_id} → {new_status}"            (for state transitions)

exit codes:
  0   Success
  1   Invalid arguments or invalid state transition
```

---

## `scripts/check-prerequisites.sh` — Verify System Dependencies

```
usage: bash scripts/check-prerequisites.sh

Verify all required tools and Python packages are available.

checks:
  - python3 >= 3.11
  - pandoc (for PDF report generation)
  - uv or pip (for package management)
  - git
  - Python packages: pandas, numpy, scikit-learn, lightgbm,
    feature_engine, joblib, pandera, plotly, matplotlib, pyyaml

stdout:
  "[OK] {dependency}" or "[MISSING] {dependency}: {install hint}"

exit codes:
  0   All prerequisites met
  1   One or more prerequisites missing
```

---

## `cases/{case-id}/src/` — Per-Task Pipeline Scripts

Each case's `src/` directory contains task-specific pipeline scripts. Invoked
directly from the case directory.

### `src/run_diag001.py`

```
usage: python src/run_diag001.py

Run the DIAG-001 pipeline for this case.

reads:  data/raw/ CSV files, spec/input-contract.md
runs:   Gate 1 → standardize_columns → compute_quality_metrics → generate_report
writes: data/interim/orders_std.parquet
        qa/gate1_report.json
        qa/quality_report.json
        outputs/DIAG-001-report.md
        outputs/DIAG-001-report.pdf
        outputs/scorecard.json
```

### `src/run_reten001.py`

```
usage: python src/run_reten001.py

Run the RETEN-001 pipeline (churn scoring).

prereq:  DIAG-001 delivered, Gate 1 PASSED
reads:   data/interim/orders_std.parquet
         data/interim/esp_events_std.parquet
runs:    build_rfm_features → build_engagement_features → merge_features
         → Gate 2 → train_churn_model → Gate 3 → generate_scores
         → Gate 4 → generate_dashboard → generate_playbook
writes:  data/processed/model_features.parquet
         models/churn_model_v{N}.pkl
         models/metrics.json
         qa/gate2_report.json
         qa/gate3_report.json
         qa/gate4_report.json
         qa/model_card.md
         outputs/churn_scores.csv
         outputs/dashboard_churn.html
         outputs/win_back_playbook.md
         outputs/RETEN-001-report.pdf
```

### `src/run_aquis001.py` (SaaS only)

```
usage: python src/run_aquis001.py

Run the AQUIS-001 pipeline (lead scoring, SaaS case only).

writes:  data/processed/lead_features.parquet
         models/lead_score_v{N}.pkl
         outputs/lead_scores.csv
         outputs/sdr_prioritization_dashboard.html
         outputs/AQUIS-001-report.pdf
```

### `src/run_aquis002.py` (Pet only)

```
usage: python src/run_aquis002.py

Run the AQUIS-002 pipeline (cohort analysis by acquisition channel, Pet only).

writes:  data/processed/cohort_by_channel.parquet
         data/processed/ltv_channel.parquet
         outputs/cohort_dashboard.html
         outputs/channel_ranking.csv
         outputs/budget_reallocation_memo.pdf
```

### `src/run_expan001.py` (Moda only)

```
usage: python src/run_expan001.py

Run the EXPAN-001 pipeline (LTV + RFM segmentation, Moda only).

writes:  data/processed/ltv_projected.parquet
         data/processed/segments.parquet
         outputs/segments_score_file.csv
         outputs/segmentation_dashboard.html
         outputs/EXPAN-001-report.pdf
```

---

## `tracker/cases.yaml` Schema Contract

```yaml
# Top-level structure
cases:
  - id: str                       # dp-{vertical}-{NNN}
    vertical: str                 # ecommerce-pet | ecommerce-moda | b2b-saas
    client_slug: str              # anonymized
    status: str                   # see Case state machine in data-model.md
    tasks:
      - id: str                   # DIAG-001 | RETEN-001 | AQUIS-001 | AQUIS-002 | EXPAN-001
        status: str               # pending | in_progress | delivered | blocked
        started_at: date | null
        deadline: date
        delivered_at: date | null
        depends_on: str | null    # task ID
    payment:
      step_1: { amount: float, status: str, date: date | null }
      step_2: { amount: float, status: str, date: date | null }
      step_3: { amount: float, status: str, date: date | null }
    alerts:
      - id: str
        type: str                 # DATA_DELAY | DEADLINE_RISK | QA_FAILED | KICKOFF_TRIGGER | HANDOFF_TRIGGER
        message: str
        created_at: datetime
        resolved_at: datetime | null
    notes: str
    created_at: date
    data_received_at: date | null
    closed_at: date | null
```
