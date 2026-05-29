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
# Activate the project venv first (required — system python lacks jinja2/pandas)
source .venv/bin/activate

# Generate dashboard for Pet case
python -m shared.generators.dashboard_generator --case-id dp-pet-001

# Generate dashboard for Moda case
python -m shared.generators.dashboard_generator --case-id dp-moda-001

# Generate dashboard for SaaS case
python -m shared.generators.dashboard_generator --case-id dp-saas-001
```

The output file is written to `cases/{case-id}/outputs/dashboard_client.html`.

---

## Validate Without Writing

```bash
python -m shared.generators.dashboard_generator --case-id dp-pet-001 --dry-run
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

1. **Header** (all pages): freshness indicator (Updated / Attention / Stale / Processing), period selector, contact
2. **Sidebar**: Navigation links for contracted tasks only + global filters (channel, segment)
3. **Overview**: KPI strip with top metric per contracted task; task summary cards with week-over-week deltas
4. **Churn & Retention** (RETEN-001, if contracted):
   - 12-week trend chart (churn rate + MRR at risk, dual axis, toggleable)
   - Risk distribution bar chart (Critical / High / Medium / Low)
   - Score table with filters (tier, churn type), sort, pagination (20/page), multi-select + CSV export
   - Win-back pipeline (5 segments: recovery potential, inactive period, estimated recoverable revenue)
   - SaaS variant: MRR donut + account list filtered by CS owner + renewal date
5. **Cohort por Canal** (AQUIS-002, if contracted):
   - LTV table by channel (D30/D90/D180/D365 + CAC + payback + quality stars)
   - Retention curve chart (M1–M12, one line per channel, toggleable)
   - Budget reallocation table with export
6. **Segmentação RFM** (EXPAN-001, if contracted):
   - Segment grid (7 cards: Champion → Lost)
   - Pareto chart (revenue vs. customer base %)
   - LTV projection bar chart (12m vs. 24m)
7. **Lead Scoring** (AQUIS-001 SaaS, if contracted):
   - SDR queue tabs (Hot / Warm / Nurture / Suppress) with counts and week deltas
   - Lead table with filters and CRM export
   - 12-week pipeline evolution chart
8. **Diagnóstico de Dados** (DIAG-001):
   - Source scorecard table (quality scores per dimension)
   - Gap list (Blocker / Risk / Info)
   - Task viability matrix
9. **Timeline**: Milestone tracker with planned vs. actual dates

---

## Troubleshooting

| Error | Cause | Fix |
|-------|-------|-----|
| `InputValidationError: missing gate4_report.json` | Gate 4 not yet run | Run `python shared/validators/gate4.py --case-id {id}` first |
| `GateDependencyError: Gate 4 status is FAILED` | Gate 4 failed | Fix the failing check and re-run Gate 4 |
| `InputValidationError: churn_scores.csv not found` | RETEN-001 not complete | RETEN-001 must be `ready` before dashboard includes that section |
| `InputValidationError: churn_history.parquet not found` | Trend data not generated | Run RETEN-001 pipeline step that outputs `churn_history.parquet` |
| `InputValidationError: dashboard_meta.json not found` | Metadata file not produced | Ensure the pipeline's final step writes `dashboard_meta.json` to `outputs/` |
| `OutputValidationError: external resource reference found` | Template has CDN link | Check templates for `http://` references; all assets must be inline |
| `OutputValidationError: Chart.js bundle not found` | Asset file missing | Ensure `shared/assets/client-dashboard/chartjs.min.js` exists |
| Dashboard file > 5MB | Score file too large | Generator caps score_records at 200 (top by score); increase if needed in `task_builder.py` |
| `ModuleNotFoundError: jinja2` | Wrong Python / no venv | Run `source .venv/bin/activate` before executing |
| Charts not rendering | task status is `pending` | Set task status to `completed`/`in_progress` in `tracker/cases.yaml` |

## Asset sizes (as built)

| Asset | File | Size |
|-------|------|------|
| Chart.js v4.5.1 | `shared/assets/client-dashboard/chartjs.min.js` | 203 KB |
| Fraunces variable woff2 | `shared/assets/client-dashboard/fonts/fraunces.woff2` | 19 KB |
| DM Sans variable woff2 | `shared/assets/client-dashboard/fonts/dm-sans.woff2` | 61 KB |
| Output (pet-001, tasks ready) | `cases/dp-pet-001/outputs/dashboard_client.html` | ~1.5 MB |
