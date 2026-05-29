# Model Card — reten-001-v1

**Case ID**: dp-moda-001
**Vertical**: ecommerce-moda
**Score Date**: 2026-05-28
**Algorithm**: LightGBM (n_estimators=200, lr=0.05, num_leaves=31)
**random_state**: 42

## Performance Metrics

| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| AUC-ROC | 0.8101 | ≥ 0.70 | ✅ |
| KS Statistic | 0.5236 | ≥ 0.25 | ✅ |
| Brier Score | 0.1665 | ≤ 0.20 | ✅ |
| Precision@Top20% | 0.994 | ≥ 0.55 | ✅ |
| Lift Decile 1 | 1.4736 | ≥ 2.0 | ⚠️ |

## Churn Label Definition

- **E-commerce**: No `completed` orders in the 90 days before reference date
- **SaaS**: Account `status` field = `churned`

## Data Splits

- Train: 80% of eligible customers (chronological split)
- Test: 20% holdout

## Intended Use

Internal scoring only. Score file valid for 30 days. Not for credit/insurance decisions.
