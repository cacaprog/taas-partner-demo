# Conectivo TaaS — Partner Demo

An internal execution platform for analytics consulting cases, built for the Conectivo Design Partner program. The platform runs three simultaneous client engagements across different verticals — each with its own data pipeline, quality gates, ML models, and client-facing dashboard — all generated from synthetic data designed to match real mid-market client shapes.

---

## What it demonstrates

| Dimension | What you'll see |
|-----------|----------------|
| **Multi-client execution** | Three verticals (pet e-commerce, fashion, B2B SaaS) running in parallel with full isolation |
| **Data quality gates** | Four automated checkpoints blocking bad data or weak models before delivery |
| **ML pipeline** | Churn scoring, lead scoring, LTV analysis, channel cohort, RFM segmentation |
| **Guardrail system** | Gate 3 automatically blocks a model with AUC 0.51 — the SaaS lead scoring case |
| **Client dashboard** | Self-contained HTML deliverable with dark/light mode, interactive tables, CSV export |
| **Synthetic data** | Statistically realistic datasets with injected known issues and channel-differentiated LTV/churn, generated in ~8 seconds |

---

## Cases

| Case ID | Vertical | Tasks | Status |
|---------|----------|-------|--------|
| `dp-pet-001` | E-commerce Pet | DIAG-001 · RETEN-001 · AQUIS-002 | Active |
| `dp-moda-001` | E-commerce Moda | DIAG-001 · RETEN-001 · EXPAN-001 | Active |
| `dp-saas-001` | B2B SaaS | DIAG-001 · AQUIS-001 · RETEN-001 | Onboarding |

**Tasks:**

- `DIAG-001` — Data readiness diagnostic: schema validation, fill rates, quality scorecard
- `RETEN-001` — Churn scoring: LightGBM model, win-back playbook, risk segmentation
- `AQUIS-001` — Lead scoring: conversion prediction with Gate 3 guardrail
- `AQUIS-002` — Channel cohort: LTV by acquisition channel, retention curves, budget reallocation
- `EXPAN-001` — RFM segmentation: customer segments, 12/24-month LTV projection

---

## Quick start

**Prerequisites:** Python 3.11+ · [uv](https://docs.astral.sh/uv/)

```bash
# Clone and set up
git clone <repo-url>
cd demo
uv sync

# Required env vars
export DISABLE_PANDERA_IMPORT_WARNING=True
```

> On subsequent sessions just prefix commands with `uv run` — no manual activation needed.

---

## Run the full demo pipeline

```bash
# 1 — Generate synthetic data for all 3 clients (~8 seconds)
uv run python -m synthetic.run_all --mode demo

# 2 — Validate inputs (Gate 1)
uv run python scripts/validate-inputs.py --case-id dp-pet-001

# 3 — Data diagnostic
uv run python cases/dp-pet-001/src/run_diag001.py

# 4 — Churn model (AUC 0.96, Gate 4 PASSED)
uv run python cases/dp-pet-001/src/run_reten001.py

# 5 — Guardrail demo: lead scoring that gets blocked (AUC 0.51)
uv run python cases/dp-saas-001/src/run_aquis001.py

# 6 — Generate and open client dashboard
uv run python cases/dp-pet-001/src/generate_client_dashboard.py
xdg-open cases/dp-pet-001/outputs/dashboard_client.html   # Linux
open cases/dp-pet-001/outputs/dashboard_client.html        # macOS
```

---

## Pre-generated dashboards

The client dashboards for all three cases are included in the repository — no pipeline run required to view them.

| Case | Dashboard | Highlights |
|------|-----------|-----------|
| Pet e-commerce | [`cases/dp-pet-001/outputs/dashboard_client.html`](cases/dp-pet-001/outputs/dashboard_client.html) | 4,763 customers scored · AUC 0.96 · Churn & cohort analysis |
| Fashion | [`cases/dp-moda-001/outputs/dashboard_client.html`](cases/dp-moda-001/outputs/dashboard_client.html) | RFM segmentation · LTV projections |
| B2B SaaS | [`cases/dp-saas-001/outputs/dashboard_client.html`](cases/dp-saas-001/outputs/dashboard_client.html) | Lead scoring blocked by Gate 3 |

Open any of these files directly in Chrome or Firefox (drag-and-drop or `xdg-open`). No server or login required — fully offline.

---

## Quality gates

| Gate | Trigger | Key threshold | If blocked |
|------|---------|---------------|------------|
| 1 — Input validation | Before DIAG-001 | customer_id fill ≥ 60% · history ≥ 12 months | DIAG-001 still runs with caveats |
| 2 — Feature quality | Before model training | Missing rate ≤ 20% · PSI < 0.2 | Model run blocked |
| 3 — Model performance | Before score file | AUC-ROC ≥ 0.70 · Lift@D1 ≥ 2.0x | Output not delivered to client |
| 4 — Output completeness | Before dashboard | ≥ 95% active customers scored | Dashboard blocked |

The SaaS lead scoring case (`AQUIS-001`) intentionally triggers Gate 3 — AUC 0.51, classified as coin-flip performance. The pipeline generates the score file for internal review but blocks client delivery automatically.

---

## Project structure

```
demo/
├── cases/
│   ├── dp-pet-001/         # E-commerce pet — primary demo case
│   │   ├── src/            # Pipeline scripts (run_*.py, generate_*.py)
│   │   ├── outputs/        # Reports, scorecard, dashboard_client.html
│   │   ├── qa/             # Gate reports (gate1–gate4), model_card.md
│   │   └── spec/           # Input contract
│   ├── dp-moda-001/        # Fashion e-commerce
│   └── dp-saas-001/        # B2B SaaS (guardrails demo)
│
├── shared/
│   ├── generators/         # Dashboard generator (Jinja2 + Chart.js)
│   │   ├── builders/       # Chart builders, insight builders, task sections
│   │   ├── readers/        # QA report readers, parquet readers
│   │   └── theme_palette.py  # Dark/light Chart.js palettes
│   ├── pipeline/           # ML pipelines (reten001, aquis001, aquis002, expan001)
│   ├── templates/          # Jinja2 dashboard templates
│   ├── assets/             # CSS (dark/light mode tokens), Chart.js, fonts
│   └── validators/         # Gate 1–4 validators
│
├── synthetic/              # Synthetic data generators (faker + scipy)
│   ├── generators/         # Per-vertical generators (pet, moda, saas)
│   ├── config/             # Statistical parameters per vertical
│   └── run_all.py          # Entry point
│
├── scripts/                # CLI utilities (validate-inputs, quality-gate)
├── tracker/cases.yaml      # Case status, deadlines, alerts
├── specs/                  # Feature specs (001–004), plans, tasks
└── tests/                  # 129 automated tests
```

---

## Tests

```bash
# Full suite (208 tests)
uv run pytest tests/ -v

# Dashboard generator + theme system only
uv run pytest tests/generators/ -v --tb=short

# Synthetic data validation (includes channel-differentiation checks)
uv run pytest tests/synthetic/ -v
```

---

## Key numbers

| Metric | Value |
|--------|-------|
| Synthetic data generation | ~8 seconds for all 3 clients |
| Pet client — customers scored | 4,763 |
| Pet client — AUC-ROC | 0.96 |
| Pet client — Precision@Top20% | 1.0 |
| Pet client — LTV ratio referral vs. TikTok | ≥ 1.5× |
| SaaS lead model AUC (blocked) | 0.51 |
| Automated tests | 208 |

---

## Tech stack

| Layer | Stack |
|-------|-------|
| Data & ML | pandas · LightGBM · scikit-learn · pandera |
| Synthetic data | faker · numpy · scipy |
| Dashboard | Jinja2 · Chart.js (vendored) · vanilla JS |
| Theming | CSS custom properties · dark/light mode · localStorage |
| QA gates | pytest · pandera schema validators |
| Config | PyYAML |

---

## Synthetic data modes

```bash
# Demo mode (seed 42) — clean, consistent results for presentations
uv run python -m synthetic.run_all --mode demo

# Dev mode (seed 99) — edge-case testing
uv run python -m synthetic.run_all --mode dev

# Stress mode (seed 777) — intentionally degraded data to test gate resilience
uv run python -m synthetic.run_all --mode stress
```

Every synthetic dataset passes the same pandera schema validators as real client data. Known issues are injected deliberately and documented in `cases/*/qa/injected_issues.json` — the quality gates are expected to find all of them.

**Channel differentiation** (pet e-commerce): each acquisition channel produces a statistically distinct customer cohort. Referral and Organic customers generate 1.45× higher order GMV, reorder 35% more frequently, and churn 40% less than the profile baseline — while TikTok customers generate 0.72× GMV, order 25% less, and churn 45% more. This makes the AQUIS-002 cohort curves and budget reallocation recommendation credible in demos.

---

## Runbook (for live demos)

See [`project/runbook.md`](project/runbook.md) for the full pitch arc: what to say, what to run, what to highlight at each step.
