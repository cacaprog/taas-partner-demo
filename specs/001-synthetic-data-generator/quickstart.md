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
python synthetic/run_all.py --mode demo --seed 42
```

Expected output:
```
[dp-pet-001] Generating orders... 42,500 rows
[dp-pet-001] Generating esp_events... 85,000 rows
[dp-pet-001] Generating subscriptions... 1,550 rows
[dp-pet-001] Writing injected_issues.json... 4 issues
[dp-moda-001] Generating orders... 24,000 rows
[dp-moda-001] Generating esp_events... 46,000 rows
[dp-moda-001] Writing injected_issues.json... 4 issues
[dp-saas-001] Generating accounts... 280 rows
[dp-saas-001] Generating product_usage... 38,000 rows
[dp-saas-001] Generating leads... 1,800 rows
[dp-saas-001] Writing injected_issues.json... 4 issues
All cases generated in 23.4s
```

---

## Validate Generated Data

```bash
python synthetic/validators/validate_synthetic.py \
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
# Pet case with 3,000 customers and 22% churn rate (for a live demo)
python synthetic/generators/pet_generator.py \
  --config synthetic/config/pet_params.yaml \
  --seed 99 \
  --output cases/dp-pet-001/data/raw/ \
  --churn-rate 0.22 \
  --n-customers 3000
```

---

## Stress Mode (QA Gate Testing)

```bash
python synthetic/run_all.py --mode stress --seed 777
```

Then run Gate 1 validation:
```bash
python scripts/validate-inputs.py --case-id dp-pet-001
```

Expected: Gate 1 report shows `status: BLOCKED` with customer_id fill rate below 60%.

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
│   │   ├── orders.csv          (~42,500 rows)
│   │   ├── esp_events.csv      (~85,000 rows)
│   │   └── subscriptions.csv   (~1,550 rows)
│   └── qa/
│       └── injected_issues.json
├── dp-moda-001/
│   ├── data/raw/
│   │   ├── orders.csv          (~24,000 rows)
│   │   └── esp_events.csv      (~46,000 rows)
│   └── qa/
│       └── injected_issues.json
└── dp-saas-001/
    ├── data/raw/
    │   ├── accounts.csv        (280 rows)
    │   ├── product_usage.csv   (~38,000 rows)
    │   └── leads.csv           (1,800 rows)
    └── qa/
        └── injected_issues.json
```
