# Data Model: AQUIS-002 Output Templates

**Branch**: `006-aquis002-output-template` | **Date**: 2026-06-02

---

## Entities

### EngagementConfig

Configuration provided by the analyst at pipeline invocation time.

| Field | Type | Notes |
|-------|------|-------|
| `case_id` | `str` | e.g., `"dp-pet-001"` |
| `vertical` | `Literal["ecommerce", "b2b-saas"]` | ICP variant selector |
| `client_label` | `str` | Display name for client (no PII) |
| `analyst` | `str` | Analyst name for report footer |
| `engagement_date` | `str` | ISO date `"YYYY-MM-DD"` |
| `cac_by_channel` | `dict[str, float]` | CAC in BRL per channel name; `{}` if not provided |
| `utm_coverage_pct` | `float \| None` | 0.0–1.0; None if not measured |
| `monthly_investment_by_channel` | `dict[str, float]` | Monthly spend in BRL; `{}` if not provided |

---

### IcpConfig

Returned by `get_config(vertical)`. Carries all ICP-specific constants and labels.

| Field | Type | Notes |
|-------|------|-------|
| `vertical` | `str` | `"ecommerce"` or `"b2b-saas"` |
| `icp_label` | `str` | e.g., `"E-commerce com Recorrência"` |
| `cohort_metric_label` | `str` | `"Receita Acumulada (R$)"` or `"MRR Retention (%)"` |
| `matrix_y_axis_label` | `str` | `"LTV 12 meses (R$)"` or `"NRR 12 meses (%)"` |
| `ltv_cac_healthy_ratio` | `float` | `3.0` for both ICPs |
| `retention_m3_range` | `tuple[float, float]` | Benchmark range for conditional formatting |
| `retention_m12_range` | `tuple[float, float]` | Benchmark range |
| `payback_typical_months` | `tuple[int, int]` | `(4, 8)` E-commerce; `(12, 18)` SaaS |
| `nrr_healthy` | `float \| None` | `None` for E-commerce; `1.00` for SaaS |
| `nrr_excellent` | `float \| None` | `None` for E-commerce; `1.10` for SaaS |
| `churn_monthly_alert` | `float \| None` | `None` for E-commerce; `0.04` for SaaS |
| `exception_91_text` | `str` | Pre-written Protocol 9.1 Limitações language |
| `exception_92_text` | `str` | Pre-written Protocol 9.2 Limitações language |
| `benchmark_box_text` | `str` | Multi-line benchmark reference box for Entregável 2 PDF |
| `report_template_path` | `Path` | Path to the Markdown template for Entregável 4 |

---

### CohortSeries

Month-by-month retention series for a single channel cohort. Populated from the processed parquet; missing windows (reference date not yet reached) are `None`.

| Field | Type | Notes |
|-------|------|-------|
| `channel` | `str` | Acquisition channel name |
| `n_customers` | `int` | Cohort size |
| `retention_m1` | `float \| None` | % retained at month 1 (D30 proxy) |
| `retention_m3` | `float \| None` | % retained at month 3 (D90 proxy) |
| `retention_m6` | `float \| None` | % retained at month 6 (D180 proxy) |
| `retention_m12` | `float \| None` | % retained at month 12 (D365 proxy) |
| `revenue_m1` | `float \| None` | Cumulative revenue/MRR at m1 (E-commerce: R$; SaaS: %) |
| `revenue_m3` | `float \| None` | |
| `revenue_m6` | `float \| None` | |
| `revenue_m12` | `float \| None` | |
| `has_sufficient_data` | `bool` | False if < 3 months of data available |

---

### ChannelSummary

One row per channel for Entregável 2. Derived from `CohortSeries` + `EngagementConfig.cac_by_channel`.

| Field | Type | Notes |
|-------|------|-------|
| `channel` | `str` | |
| `cac_brl` | `float \| None` | From `EngagementConfig`; `None` if not provided |
| `ltv_12m_brl` | `float \| None` | Average LTV at 12 months |
| `ltv_24m_brl` | `float \| None` | Projected (extrapolated); `None` if insufficient data |
| `payback_months` | `float \| None` | Month when cumulative revenue > CAC; `None` if uncomputable |
| `ltv_cac_ratio` | `float \| None` | `ltv_12m / cac`; `None` if either is missing |
| `nrr_12m` | `float \| None` | Net Revenue Retention at 12m; SaaS only; `None` for E-commerce |
| `is_insufficient` | `bool` | True if channel flagged as "dados insuficientes" |

---

### BudgetMatrixPoint

One data point per channel for Entregável 3 quadrant plot.

| Field | Type | Notes |
|-------|------|-------|
| `channel` | `str` | |
| `x_value` | `float \| None` | CAC (BRL) — x-axis for both ICPs |
| `y_value` | `float \| None` | LTV 12m (E-commerce) or NRR 12m % (SaaS) — y-axis |
| `quadrant` | `Literal["scale", "optimize", "review", "pause"] \| None` | Derived from thresholds |
| `recommendation_text` | `str` | Per-quadrant pre-written text |

Quadrant mapping:
- `"scale"`: High Y, Low X → "Escalar — maior retorno por real investido"
- `"optimize"`: High Y, High X → "Otimizar — retorno alto, mas CAC elevado"
- `"review"`: Low Y, Low X → "Testar — potencial não confirmado"
- `"pause"`: Low Y, High X → "Revisar ou pausar — baixo retorno relativo"

---

### ExceptionFlags

Computed by the orchestrator before building Entregável 4.

| Field | Type | Notes |
|-------|------|-------|
| `utm_coverage_low` | `bool` | True if `utm_coverage_pct < 0.70` or `utm_coverage_pct is None` |
| `all_channels_ltv_below_cac` | `bool` | True if all channels have `ltv_cac_ratio < 1.0` |

---

### DeliverableManifest

Written to `cases/{case-id}/outputs/aquis002/manifest.json` at end of run.

| Field | Type | Notes |
|-------|------|-------|
| `case_id` | `str` | |
| `vertical` | `str` | |
| `generated_at` | `str` | ISO datetime |
| `pii_check` | `Literal["PASSED", "FAILED", "SKIPPED"]` | |
| `pii_detections` | `list[dict]` | Empty if passed |
| `page_count_e4` | `int \| None` | Page count of Entregável 4 PDF |
| `page_limit_e4_ok` | `bool \| None` | True if ≤ 15 pages |
| `exception_flags` | `dict` | Serialized `ExceptionFlags` |
| `files` | `list[str]` | Paths of all generated files relative to `outputs/aquis002/` |

---

## State Transitions

```
EngagementConfig + IcpConfig
        │
        ▼
[aquis002.py already ran]
cohort_by_channel.parquet + ltv_channel.parquet
        │
        ▼
CohortSeries (per channel) ──→ Entregável 1 XLSX + PDF
        │
        ▼
ChannelSummary (per channel) ──→ Entregável 2 XLSX + PDF
        │
        ▼
BudgetMatrixPoint (per channel) ──→ Entregável 3 PDF
        │
        ▼
ExceptionFlags ──→ Entregável 4 report PDF (≤15p)
        │
        ▼
[Entregáveis 1–4 assembled] ──→ Entregável 5 PPTX + PDF
        │
        ▼
PII check + page count assertion
        │
        ▼
DeliverableManifest (manifest.json)
```

---

## Validation Rules

- `CohortSeries.has_sufficient_data = False` when fewer than 2 of the 4 retention windows are populated.
- `ChannelSummary.ltv_cac_ratio` is only computed when both `ltv_12m_brl` and `cac_brl` are non-None.
- `BudgetMatrixPoint.quadrant` is only assigned when both `x_value` and `y_value` are non-None; otherwise `None` and the point renders as unlabeled in the matrix.
- `DeliverableManifest.page_count_e4` triggers a warning (not hard error by default) when > 15.
