# Quickstart & Validation Guide: Realistic Channel-Differentiated Synthetic Data

**Feature**: `010-realistic-synthetic-data`
**Phase**: 1 — Design
**Date**: 2026-06-16

## Prerequisites

- Python 3.11+ environment with dependencies installed (`pip install -e .` or equivalent)
- Working directory: repo root (`demo/`)
- No prior data regeneration required; the test suite handles its own temp directories

---

## Step 1: Verify Config Changes Pass Schema Validation (Gate 1)

After adding the two new keys to `pet_params.yaml` and wiring up the generator, run the
existing schema validator to confirm Gate 1 still passes:

```bash
uv run pytest tests/synthetic/test_validate_synthetic.py -v
```

**Expected outcome**: All tests pass. If any fail, the new modifier values pushed a distribution
outside a pandera schema range — inspect the failing assertion and adjust the modifier value.

---

## Step 2: Run the Extended Test Suite

The new test functions (to be added in `tests/synthetic/test_pet_generator.py`) verify channel
differentiation numerically:

```bash
uv run pytest tests/synthetic/test_pet_generator.py -v
```

**Expected outcome**:

| Test | What it checks | Pass condition |
|------|----------------|----------------|
| `test_orders_required_columns` | Schema unchanged | All required columns present |
| `test_orders_gmv_mostly_positive` | GMV range unaffected | < 2% negative GMV on completed |
| `test_orders_date_in_range` | Date range unaffected | All dates within history window |
| `test_channel_ltv_differentiation` | SC-002 | LTV ratio referral/tiktok ≥ 1.5× at M12 |
| `test_channel_churn_differentiation` | SC-003 | Referral churn ≤ 12%, TikTok churn ≥ 25% |
| `test_channel_retention_spread` | SC-001 | M12 retention spread ≥ 15pp |
| `test_generator_determinism` | SC-006 | Two runs with seed=42 produce identical files |

---

## Step 3: Regenerate DP-PET-001 Synthetic Data

```bash
uv run python -m synthetic.run_all --mode demo
```

**Expected output** (console):
```
[dp-pet-001] orders.csv        ~38,000–42,000 rows
[dp-pet-001] esp_events.csv    ~115,000–125,000 rows
[dp-pet-001] subscriptions.csv ~1,500–1,600 rows
[dp-pet-001] injected_issues   5 issues
```

Row counts shift slightly because channel-adjusted order frequencies affect the total number
of orders per customer. The injected issue count remains 5 (unchanged).

---

## Step 4: Run AQUIS-002 Cohort Analysis and Inspect Output

```bash
uv run python cases/dp-pet-001/src/run_aquis002.py
```

Open `cases/dp-pet-001/outputs/aquis002/01_cohort_curves.xlsx` and check the **Dados** sheet.

**What to verify manually**:

1. **SC-001 (retention spread ≥ 15pp at M12)**:
   - Find the `Retencao M12 (D365)` column
   - The highest retention channel (expect: `referral` or `organic`) minus the lowest
     (expect: `tiktok` or `other`) should be ≥ 0.15

2. **SC-002 (LTV ratio ≥ 1.5× referral vs. tiktok at M12)**:
   - Find the `LTV M12 (D365)` (or equivalent revenue metric) column
   - `referral_ltv_m12 / tiktok_ltv_m12` ≥ 1.50

3. **SC-005 (budget reallocation identifies an underinvested channel)**:
   - Check `cases/dp-pet-001/outputs/aquis002/` for the budget matrix deliverable
   - Expect `referral` or `organic` to appear in the "underinvested / high-ROI" tier

---

## Step 5: Verify Determinism (SC-006)

Run the generator twice with the same seed and compare output files:

```bash
uv run python -m synthetic.run_all --mode demo
cp cases/dp-pet-001/data/raw/orders.csv /tmp/orders_run1.csv

uv run python -m synthetic.run_all --mode demo
diff /tmp/orders_run1.csv cases/dp-pet-001/data/raw/orders.csv
```

**Expected outcome**: `diff` produces no output (files are identical).

---

## Step 6: Smoke Test All Three Modes

```bash
uv run python -m synthetic.run_all --mode demo
uv run python -m synthetic.run_all --mode dev
uv run python -m synthetic.run_all --mode stress
uv run pytest tests/synthetic/test_validate_synthetic.py -v
```

**Expected outcome**: All three modes generate without errors and Gate 1 validation passes
for all three output sets (SC-004).

---

## Artifacts Reference

| Artifact | Path | What it defines |
|----------|------|-----------------|
| Config extension | `synthetic/config/pet_params.yaml` | New modifier keys + values |
| Generator changes | `synthetic/generators/pet_generator.py` | Modifier application logic |
| New test assertions | `tests/synthetic/test_pet_generator.py` | SC-001/002/003/006 numeric checks |
| Data model | [data-model.md](data-model.md) | Entity fields, constraints, state |
| Research decisions | [research.md](research.md) | Design rationale + value calibration |
