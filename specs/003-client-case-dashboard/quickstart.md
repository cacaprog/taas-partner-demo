# Quickstart: Client Case Dashboard Generator

**Feature**: 003-client-case-dashboard | **Date**: 2026-05-29

---

## Prerequisites

- QA Gate 4 must have passed for all `ready` tasks in the case
- Python 3.11+ with project dependencies installed (`pip install -r requirements.txt`)
- Working directory: repository root (`/home/cairo/taas-partner-demo/demo`)

---

## Generate a Dashboard

```bash
# Generate dashboard for Pet case
python shared/generators/dashboard_generator.py --case-id dp-pet-001

# Generate dashboard for Moda case
python shared/generators/dashboard_generator.py --case-id dp-moda-001

# Generate dashboard for SaaS case
python shared/generators/dashboard_generator.py --case-id dp-saas-001
```

The output file is written to `cases/{case-id}/outputs/dashboard_client.html`.

---

## Validate Without Writing

```bash
python shared/generators/dashboard_generator.py --case-id dp-pet-001 --dry-run
```

Validates all inputs and renders the context but writes no file. Useful for pre-flight checks before handoff.

---

## Using the Case Wrapper Scripts

Each case has a thin wrapper for convenience:

```bash
python cases/dp-pet-001/src/generate_client_dashboard.py
python cases/dp-moda-001/src/generate_client_dashboard.py
python cases/dp-saas-001/src/generate_client_dashboard.py
```

---

## Run Tests

```bash
pytest tests/generators/test_dashboard_generator.py -v
```

Tests use synthetic fixture data from `cases/*/data/` in `demo` mode (seed=42).

---

## Viewing the Dashboard

```bash
# macOS
open cases/dp-pet-001/outputs/dashboard_client.html

# Linux
xdg-open cases/dp-pet-001/outputs/dashboard_client.html
```

Or navigate to the file in your browser.

---

## What to Expect

The generated dashboard contains:

1. **Header**: Case ID, vertical, project start date, contact
2. **Task navigation**: Tabs for each contracted task; completed tasks have a checkmark
3. **Task sections**: For each contracted task, in order:
   - Status badge (Ready / In Progress / Pending / Blocked)
   - 2–4 inline insight metrics
   - Interactive Plotly charts
   - Download buttons for deliverables
   - Collapsible import guide (for score files)
   - Collapsible model card summary (for score files)
4. **Timeline**: Visual progress tracker with planned vs. actual dates

---

## Troubleshooting

| Error | Cause | Fix |
|-------|-------|-----|
| `InputValidationError: missing gate4_report.json` | Gate 4 not yet run | Run `python shared/validators/gate4.py --case-id {id}` first |
| `GateDependencyError: Gate 4 status is FAILED` | Gate 4 failed | Fix the failing check and re-run Gate 4 |
| `InputValidationError: churn_scores.csv not found` | RETEN-001 not complete | RETEN-001 must be `ready` before dashboard includes that section |
| `OutputValidationError: external resource reference found` | Template has CDN link | Check templates for `http://` references; all assets must be inline |
| Dashboard file > 5MB | Too many high-resolution charts | Reduce Plotly chart resolution or switch scatter to a sampled subset |
