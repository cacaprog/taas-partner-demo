# Model Card — reten-001-saas-v1

**Case ID**: dp-saas-001
**Vertical**: b2b-saas
**Score Date**: 2026-06-04
**Algorithm**: LightGBM (n_estimators=200, lr=0.05, num_leaves=31)
**random_state**: 42

## Performance Metrics

| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| AUC-ROC | 1.0 | ≥ 0.70 | ✅ |
| KS Statistic | 1.0 | ≥ 0.25 | ✅ |
| Brier Score | 0.0 | ≤ 0.20 | ✅ |
| Precision@Top20% | 1.0 | ≥ 0.55 | ✅ |
| Lift Decile 1 | 4.3077 | ≥ 2.0 | ✅ |

## Churn Label Definition

- **E-commerce**: No `completed` orders in the 90 days before reference date
- **SaaS**: Account `status` field = `churned`

## Data Splits

- Train: 80% of eligible customers (chronological split)
- Test: 20% holdout

## Intended Use

Internal scoring only. Score file valid for 30 days. Not for credit/insurance decisions.
