# Pipeline Runbook

Complete operator reference for running cases end-to-end: data creation, model training, report generation, and dashboard.

---

## Setup (run once per terminal session)

```bash
cd /home/cairo/taas-partner-demo/demo
export PYTHONPATH=/home/cairo/taas-partner-demo/demo
export DISABLE_PANDERA_IMPORT_WARNING=True
PY=.venv/bin/python3
```

---

## Step 1 — Generate synthetic data

Creates raw CSV files for all three cases with injected data quality issues.

```bash
$PY synthetic/run_all.py --mode demo --seed 42
```

**Expect**: ~7s, 3 clients × their respective row counts, `injected_issues` logged per case.

---

## Step 2 — Validate inputs (Gate 1)

```bash
$PY scripts/validate-inputs.py --case-id dp-pet-001
$PY scripts/validate-inputs.py --case-id dp-moda-001
$PY scripts/validate-inputs.py --case-id dp-saas-001
```

**Expect**: `PASSED_WITH_WARNINGS` (guest checkout, negative GMV flagged as caveats — not blockers).

---

## Step 3 — Run task pipelines (per case)

These train the models, produce score files, and run Gates 2–4 internally.

**dp-pet-001** (E-commerce pet — primary demo):
```bash
$PY cases/dp-pet-001/src/run_diag001.py     # Data quality audit
$PY cases/dp-pet-001/src/run_reten001.py    # Churn model → AUC 0.96, Gate 4 PASSED
$PY cases/dp-pet-001/src/run_aquis002.py    # Channel attribution
```

**dp-moda-001** (E-commerce fashion):
```bash
$PY cases/dp-moda-001/src/run_diag001.py
$PY cases/dp-moda-001/src/run_reten001.py
$PY cases/dp-moda-001/src/run_expan001.py   # RFM segments + LTV
```

**dp-saas-001** (B2B SaaS — guardrails demo):
```bash
$PY cases/dp-saas-001/src/run_diag001.py
$PY cases/dp-saas-001/src/run_reten001.py
$PY cases/dp-saas-001/src/run_aquis001.py   # Gate 3 BLOCKED — AUC 0.51 (intended)
```

Outputs land in `cases/<case-id>/outputs/` — score CSVs, playbooks, QA reports.

---

## Step 4 — Generate 4-panel reports

Reads pipeline artifacts from `outputs/` and renders a styled HTML + PDF report per task.

```bash
# Single report
uv run python -m shared.generators.report_generator \
  --case-id dp-pet-001 --task-id RETEN-001

# Dry-run (validates without writing)
uv run python -m shared.generators.report_generator \
  --case-id dp-saas-001 --task-id AQUIS-001 --dry-run
```

**Valid combinations:**

| Case | Task IDs |
|------|----------|
| `dp-saas-001` | `DIAG-001`, `RETEN-001`, `AQUIS-001` |
| `dp-pet-001` | `DIAG-001`, `RETEN-001` |
| `dp-moda-001` | `DIAG-001`, `RETEN-001`, `EXPAN-001` |

**Outputs**: `cases/<case-id>/outputs/report_<TASK-ID>.html` + `.pdf`

Run this step after the task pipelines (Step 3). The reports are static per-task PDF deliverables; the dashboard (Step 5) is the separate multi-tab interactive deliverable. Both read from the same pipeline artifacts.

---

## Step 5 — Generate interactive dashboard

```bash
$PY cases/dp-pet-001/src/generate_client_dashboard.py
xdg-open cases/dp-pet-001/outputs/dashboard_client.html
```

---

## Step 6 — Run tests

```bash
uv run pytest tests/generators/ -v --tb=short
```

---

## Gate reference

| Gate | Checks | Pass threshold | If blocked |
|------|--------|----------------|------------|
| 1 | Schema, fill rates, history | customer_id ≥ 60%, 12+ months | DIAG-001 still runs |
| 2 | Feature engineering | All required columns present | Model run blocked |
| 3 | Model performance | AUC-ROC ≥ 0.70 | Output not delivered |
| 4 | Output schema + coverage | ≥ 95% customers scored | Dashboard blocked |

Gate 4 also smoke-tests all registered report templates as part of the same check.

---

## Quick copy-paste strip

```bash
# Setup
cd /home/cairo/taas-partner-demo/demo
export PYTHONPATH=/home/cairo/taas-partner-demo/demo
export DISABLE_PANDERA_IMPORT_WARNING=True
PY=.venv/bin/python3

# Data
$PY synthetic/run_all.py --mode demo --seed 42

# Gate 1
$PY scripts/validate-inputs.py --case-id dp-pet-001

# Pipelines — pet (primary)
$PY cases/dp-pet-001/src/run_diag001.py
$PY cases/dp-pet-001/src/run_reten001.py

# Reports — pet
uv run python -m shared.generators.report_generator --case-id dp-pet-001 --task-id DIAG-001
uv run python -m shared.generators.report_generator --case-id dp-pet-001 --task-id RETEN-001

# Dashboard — pet
$PY cases/dp-pet-001/src/generate_client_dashboard.py
xdg-open cases/dp-pet-001/outputs/dashboard_client.html

# Guardrails demo — SaaS (Gate 3 blocks)
$PY cases/dp-saas-001/src/run_aquis001.py

# Tests
uv run pytest tests/generators/ -v --tb=short
```

---

## See also

- [generating-reports.md](generating-reports.md) — `ReportGenerator` CLI flags, Python API, and how the pipeline works internally
- [project/runbook.md](../project/runbook.md) — pitch-arc demo script with talking points, expected terminal output, and what to highlight for each act
- [specs/008-output-template-design/plan.md](../specs/008-output-template-design/plan.md) — architecture and design decisions behind the 4-panel report template
