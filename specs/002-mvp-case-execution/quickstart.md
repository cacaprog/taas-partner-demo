# Quickstart: MVP Internal Case Execution Platform

**Branch**: `002-mvp-case-execution` | **Date**: 2026-05-28

---

## Prerequisites

```bash
bash scripts/check-prerequisites.sh
```

Must show `[OK]` for: Python 3.11+, pandoc, pandas, scikit-learn, lightgbm,
feature_engine, joblib, pandera, plotly, pyyaml.

Install Python dependencies:
```bash
source .venv/bin/activate   # or: uv venv .venv && uv pip install -r requirements.txt
```

Install pandoc (for PDF reports): see https://pandoc.org/installing.html

---

## Starting a New Case

```bash
# 1. Bootstrap directory structure
bash scripts/new-case.sh dp-pet-001

# 2. Copy task specs into place
cp shared/templates/task-spec-DIAG-001.md cases/dp-pet-001/spec/
cp shared/templates/task-spec-RETEN-001.md cases/dp-pet-001/spec/
cp shared/templates/task-spec-AQUIS-002.md cases/dp-pet-001/spec/

# 3. Fill input contract during onboarding call
# Edit: cases/dp-pet-001/spec/input-contract.md

# 4. Add case to tracker
# Edit: tracker/cases.yaml — add new case entry with status: ONBOARDING
```

---

## Executing DIAG-001 (Gate 1 + Data Readiness Report)

```bash
# Place client raw data in cases/dp-pet-001/data/raw/
# (orders.csv, esp_events.csv, subscriptions.csv for pet case)

# Run Gate 1 validation
python scripts/validate-inputs.py --case-id dp-pet-001

# If gate passes (exit 0), run full DIAG-001 pipeline
cd cases/dp-pet-001 && python src/run_diag001.py && cd -

# Update tracker
python scripts/update-tracker.py --case-id dp-pet-001 --task-id DIAG-001 --set-delivered
```

Expected output files:
- `cases/dp-pet-001/outputs/DIAG-001-report.pdf`
- `cases/dp-pet-001/outputs/scorecard.json`
- `cases/dp-pet-001/qa/gate1_report.json`

---

## Executing RETEN-001 (Churn Scoring)

```bash
# Prerequisite: DIAG-001 delivered and Gate 1 passed

cd cases/dp-pet-001 && python src/run_reten001.py && cd -

# Gates 2, 3, and 4 run automatically within this script.
# If any gate blocks, the script exits with code 2 and logs to qa/.

# Update tracker after successful delivery
python scripts/update-tracker.py --case-id dp-pet-001 --task-id RETEN-001 --set-delivered
```

Expected deliverables (in `cases/dp-pet-001/outputs/`):
- `churn_scores.csv` — score file for ESP import
- `dashboard_churn.html` — open in any browser
- `win_back_playbook.md` + PDF
- `RETEN-001-report.pdf`

---

## Checking Case Status and Alerts

```bash
# Evaluate all cases for alerts
python scripts/update-tracker.py

# View current tracker state
cat tracker/cases.yaml
```

Sample alert output:
```
[ALERT] dp-pet-001: DEADLINE_RISK — RETEN-001 deadline in 2 days; current status: in_progress
[ALERT] dp-moda-001: KICKOFF_TRIGGER — DIAG-001 delivered; start main tasks, request payment step 2
```

---

## Running QA Gates Manually

```bash
# Run Gate 3 (model performance check) for a specific task
python scripts/quality-gate.py --case-id dp-pet-001 --gate 3 --task-id RETEN-001

# View the gate report
cat cases/dp-pet-001/qa/gate3_report.json | python3 -m json.tool
```

---

## Using Synthetic Data for Testing

Generate demo-mode synthetic data before any real client data arrives:

```bash
python synthetic/run_all.py --mode demo --seed 42
# Data lands in cases/*/data/raw/ — pipeline treats it identically to real data

# Then run DIAG-001 on synthetic pet data
python scripts/validate-inputs.py --case-id dp-pet-001
cd cases/dp-pet-001 && python src/run_diag001.py && cd -
```

---

## Closing a Case

```bash
# After handoff session and feedback session completed:
# 1. Fill learning record
# Edit: cases/dp-pet-001/feedback/learning_record.md

# 2. Close the case
python scripts/update-tracker.py --case-id dp-pet-001 --set-status CASE_CLOSED

# 3. Append to consolidated learnings
# Edit: tracker/learnings.md — add key findings from this case
```

---

## Directory Reference

| What you need | Where it lives |
|---------------|----------------|
| Case state and alerts | `tracker/cases.yaml` |
| Consolidated learnings | `tracker/learnings.md` |
| QA gate results | `cases/{id}/qa/gate{N}_report.json` |
| Model documentation | `cases/{id}/qa/model_card.md` |
| Client deliverables | `cases/{id}/outputs/` |
| Synthetic test data | `cases/{id}/data/raw/` (after `run_all.py`) |
| Shared validators | `shared/validators/gate{N}.py` |
| Shared schemas | `shared/schemas/` |
