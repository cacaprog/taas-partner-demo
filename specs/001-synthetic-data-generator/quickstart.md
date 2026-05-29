# Quickstart: Synthetic Data Generator

**Branch**: `001-synthetic-data-generator` | **Date**: 2026-05-28

---

## Prerequisites

The generator runs inside the main MVP Python environment. Ensure the following
are available (same environment as the MVP pipeline):

```bash
python --version   # must be 3.11+
pip show faker numpy pandas scipy pyyaml pandera   # all must be installed
```

Install if needed:
```bash
pip install "faker==24.*" "numpy==1.26.*" "pandas==2.*" "scipy==1.12.*" \
            "pyyaml==6.*" "pandera==0.18.*"
```

The `cases/` directory structure must exist. If not yet bootstrapped:
```bash
bash scripts/new-case.sh dp-pet-001
bash scripts/new-case.sh dp-moda-001
bash scripts/new-case.sh dp-saas-001
```

---

## Generate All Three Cases (Demo Mode)

```bash
# From repository root
python -m synthetic.run_all --mode demo --seed 42
```

Expected output (row counts are approximate; validated 2026-05-29):
```
[dp-pet-001] orders.csv        ~39,500 rows
[dp-pet-001] esp_events.csv    ~155,000 rows
[dp-pet-001] subscriptions.csv ~1,540 rows
[dp-pet-001] injected_issues   5 issues
[dp-moda-001] orders.csv     ~20,900 rows
[dp-moda-001] esp_events.csv ~83,500 rows
[dp-moda-001] injected_issues 4 issues
[dp-saas-001] accounts.csv      280 rows
[dp-saas-001] product_usage.csv ~98,000 rows
[dp-saas-001] leads.csv         1,800 rows
[dp-saas-001] injected_issues   4 issues
All cases generated in ~7s
```

---

## Validate Generated Data

```bash
python -m synthetic.validators.validate_synthetic \
  --case-id dp-pet-001 \
  --data-dir cases/dp-pet-001/data/raw/
```

A healthy output looks like:
```json
{
  "case_id": "dp-pet-001",
  "all_passed": true,
  "checks": [
    {"name": "schema_compliance", "passed": true},
    {"name": "customer_id_fill_rate", "value": 0.720, "threshold": 0.60, "passed": true},
    {"name": "history_months", "value": 18.3, "threshold": 18, "passed": true}
  ],
  "injected_issues_detected": 4,
  "injected_issues_total": 4
}
```

---

## Generate a Single Case with Custom Parameters

```bash
# Pet case with 3,000 customers via run_all (use --n-customers to override)
python -m synthetic.run_all \
  --mode dev \
  --seed 99 \
  --n-customers 3000
```

> Note: Individual generators do not have standalone CLI entry points.
> Use `python -m synthetic.run_all` with `--n-customers N` to control customer count.

---

## Stress Mode (QA Gate Testing)

```bash
python -m synthetic.run_all --mode stress --seed 777
```

Then run Gate 1 validation:
```bash
python -m shared.validators.gate1 --case-id dp-pet-001 --data-dir cases/dp-pet-001/data/raw/
```

Expected: Gate 1 report shows `status: PASSED_WITH_WARNINGS` with `customer_id_fill_rate` in
`warnings` (~55% fill rate vs 60% threshold). History spans ~30 months, so history_months is not
a blocker. To trigger a hard `BLOCKED` status, use a dataset covering fewer than 12 months.

---

## Verify Statistical Realism

After generating demo-mode data, open the verification notebook:

```bash
jupyter notebook synthetic/notebooks/verify_synthetic_realism.ipynb
```

Run all cells. All checkboxes in the output MUST be green before using the data
in a demo or pipeline run.

---

## Seed Reference

| Mode | Default Seed | When to Use |
|------|-------------|-------------|
| `demo` | 42 | Presentations, handoffs, client demos |
| `dev` | 99 | Development, edge-case testing |
| `stress` | 777 | QA gate blocking validation |

Override seed at any time with `--seed INT`. Same seed = same data, always.

---

## File Locations After Generation

```
cases/
├── dp-pet-001/
│   ├── data/raw/
│   │   ├── orders.csv          (~39,500 rows)
│   │   ├── esp_events.csv      (~155,000 rows)
│   │   └── subscriptions.csv   (~1,540 rows)
│   └── qa/
│       └── injected_issues.json
├── dp-moda-001/
│   ├── data/raw/
│   │   ├── orders.csv          (~20,900 rows)
│   │   └── esp_events.csv      (~83,500 rows)
│   └── qa/
│       └── injected_issues.json
└── dp-saas-001/
    ├── data/raw/
    │   ├── accounts.csv        (280 rows)
    │   ├── product_usage.csv   (~98,000 rows)
    │   └── leads.csv           (1,800 rows)
    └── qa/
        └── injected_issues.json
```
