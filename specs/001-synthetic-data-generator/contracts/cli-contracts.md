# CLI Contracts: Synthetic Data Generator

**Branch**: `001-synthetic-data-generator` | **Date**: 2026-05-28

All scripts are invoked from the repository root. Exit codes: `0` = success,
`1` = argument error, `2` = generation error (e.g., parametric constraint violation).

---

## `synthetic/run_all.py` — Full Three-Case Runner

```
usage: python synthetic/run_all.py [--mode MODE] [--seed SEED] [--output-dir DIR]

Generate synthetic datasets for all three Design Partner cases.

options:
  --mode {demo,dev,stress}
                        Generation mode (default: demo)
                        demo:   seed=42, clean data, plausible AUC 0.77
                        dev:    seed=99, higher noise and edge cases
                        stress: seed=777, degraded data that triggers QA Gate blocking
  --seed INT            Override the mode's default seed (default: per-mode)
  --output-dir DIR      Root output directory (default: cases/)
                        Files are written to DIR/{case-id}/data/raw/

outputs:
  cases/dp-pet-001/data/raw/orders.csv
  cases/dp-pet-001/data/raw/esp_events.csv
  cases/dp-pet-001/data/raw/subscriptions.csv
  cases/dp-moda-001/data/raw/orders.csv
  cases/dp-moda-001/data/raw/esp_events.csv
  cases/dp-saas-001/data/raw/accounts.csv
  cases/dp-saas-001/data/raw/product_usage.csv
  cases/dp-saas-001/data/raw/leads.csv
  cases/{case-id}/qa/injected_issues.json   (one per case)

stdout:
  Progress lines: "[{case_id}] Generating {table}... {n} rows"
  Completion summary: "All cases generated in {elapsed:.1f}s"

stderr:
  Error messages only
```

**Invariants**:
- If `--seed` is provided alongside `--mode`, `--seed` takes precedence.
- Existing files in output directories are silently overwritten.
- On success, exits with code 0 and prints completion summary to stdout.
- On any generation error, prints error to stderr and exits with code 2 before any
  partial output is committed (atomic per-case: all files for a case are written only
  after all are generated in memory).

---

## `synthetic/generators/pet_generator.py` — Pet Case Generator

```
usage: python synthetic/generators/pet_generator.py
         --config PATH --seed INT --output DIR
         [--churn-rate FLOAT] [--n-customers INT]

Generate synthetic data for DP-PET-001.

required:
  --config PATH         Path to config YAML (e.g., synthetic/config/pet_params.yaml)
  --seed INT            Random seed (integer)
  --output DIR          Output directory for CSV files (e.g., cases/dp-pet-001/data/raw/)

optional:
  --churn-rate FLOAT    Override overall churn rate (0.0 – 1.0, default: from config)
  --n-customers INT     Override number of customers (≥ 200, default: from config)

outputs:
  {output}/orders.csv
  {output}/esp_events.csv
  {output}/subscriptions.csv
  {output}/../../../qa/injected_issues.json
```

---

## `synthetic/generators/moda_generator.py` — Moda Case Generator

```
usage: python synthetic/generators/moda_generator.py
         --config PATH --seed INT --output DIR
         [--n-customers INT]

required:
  --config PATH         Path to config YAML (e.g., synthetic/config/moda_params.yaml)
  --seed INT            Random seed
  --output DIR          Output directory

optional:
  --n-customers INT     Override number of customers (≥ 200, default: from config)

outputs:
  {output}/orders.csv
  {output}/esp_events.csv
  {output}/../../../qa/injected_issues.json
```

---

## `synthetic/generators/saas_generator.py` — SaaS Case Generator

```
usage: python synthetic/generators/saas_generator.py
         --config PATH --seed INT --output DIR
         [--n-accounts INT]

required:
  --config PATH         Path to config YAML (e.g., synthetic/config/saas_params.yaml)
  --seed INT            Random seed
  --output DIR          Output directory

optional:
  --n-accounts INT      Override number of accounts (≥ 50, default: from config)

outputs:
  {output}/accounts.csv
  {output}/product_usage.csv
  {output}/leads.csv
  {output}/../../../qa/injected_issues.json
```

---

## `synthetic/validators/validate_synthetic.py` — Schema + Issue Validator

```
usage: python synthetic/validators/validate_synthetic.py
         --case-id CASE_ID --data-dir DIR

Validate generated data against the production schema validators and confirm
that injected issues appear as expected findings.

required:
  --case-id {dp-pet-001,dp-moda-001,dp-saas-001}
  --data-dir DIR        Path to the case's data/raw/ directory

outputs (stdout): JSON report:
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

exit codes:
  0   All checks passed (including expected injected issues detected)
  1   Argument error
  2   Schema validation error (unexpected failure — not an injected issue)
```

---

## Config File Contracts

### `synthetic/config/global_params.yaml`

```yaml
# Required fields
random_seed: int                    # default seed for demo mode
faker_locale: str                   # must be valid Faker locale
history_start: "YYYY-MM-DD"
history_end: "YYYY-MM-DD"
snapshot_date: "YYYY-MM-DD"         # history_start ≤ snapshot_date ≤ history_end

# Data quality injection rates (all float, 0.0–1.0)
data_quality_issues:
  guest_checkout_rate: float        # fraction of orders without customer_id
  utm_missing_rate: float           # fraction of orders without channel_source
  email_duplicate_rate: float       # fraction of emails that are duplicated
  order_date_future_rate: float     # fraction of orders with future dates
  negative_gmv_rate: float          # fraction of orders with negative GMV

# Scale
n_customers_default: int            # default customer count across e-comm cases
n_orders_per_active_customer: float # mean orders per active customer
```

### `synthetic/config/pet_params.yaml` / `moda_params.yaml` / `saas_params.yaml`

Must contain: `vertical`, `case_id`, and all parameters referenced in the
generator's `data-model.md`. Additional fields are ignored. Missing required
fields cause exit code 1 with a descriptive error message.

---

## `qa/injected_issues.json` Contract

Written by each generator to `cases/{case-id}/qa/injected_issues.json`.

```json
{
  "case_id": "string",
  "generated_at": "ISO-8601 datetime",
  "seed": "integer",
  "mode": "demo|dev|stress",
  "injected_issues": [
    {
      "id": "string (e.g., pet-issue-001)",
      "type": "string (see data-model.md for valid types)",
      "description": "string",
      "rate": "float",
      "expected_finding": "string",
      "severity": "low|medium|high|blocking",
      "affected_table": "string (CSV filename)",
      "affected_column": "string or null"
    }
  ]
}
```
