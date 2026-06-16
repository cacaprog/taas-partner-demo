# Model Card — reten-001-v1

**Case ID**: dp-pet-001
**Vertical**: ecommerce-pet
**Score Date**: 2026-06-16
**Algorithm**: LightGBM (n_estimators=200, lr=0.05, num_leaves=31)
**random_state**: 42

## Performance Metrics

| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| AUC-ROC | 0.9488 | ≥ 0.70 | ✅ |
| KS Statistic | 0.8004 | ≥ 0.25 | ✅ |
| Brier Score | 0.0818 | ≤ 0.20 | ✅ |
| Precision@Top20% | 1.0 | ≥ 0.55 | ✅ |
| Lift Decile 1 | 1.4144 | ≥ 2.0 | ⚠️ |

## Churn Label Definition

- **E-commerce**: No `completed` orders in the 90 days before reference date
- **SaaS**: Account `status` field = `churned`

## Data Splits

- Train: 80% of eligible customers (chronological split)
- Test: 20% holdout

## Intended Use

Internal scoring only. Score file valid for 30 days. Not for credit/insurance decisions.
