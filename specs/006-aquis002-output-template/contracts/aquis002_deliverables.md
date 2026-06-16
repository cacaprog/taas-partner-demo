# Interface Contract: aquis002_deliverables.run()

**Module**: `shared/pipeline/aquis002_deliverables.py`
**Pattern**: Mirrors `shared/pipeline/diag001_deliverables.run()`

---

## Function Signature

```python
def run(
    case_id: str,
    vertical: str,
    engagement_config: dict | None = None,
    strict_page_limit: bool = False,
) -> DeliverableManifest
```

---

## Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `case_id` | `str` | Yes | Case identifier; must match an existing `cases/{case_id}/` directory |
| `vertical` | `str` | Yes | ICP variant: `"ecommerce"` or `"b2b-saas"` |
| `engagement_config` | `dict \| None` | No | Overrides for `EngagementConfig` fields (client_label, cac_by_channel, utm_coverage_pct, etc.) |
| `strict_page_limit` | `bool` | No | If `True`, raises `DeliverablePageLimitError` when Entregável 4 exceeds 15 pages; default `False` emits a warning only |

---

## Preconditions

The following files MUST exist before calling `run()`:

```
cases/{case_id}/data/processed/cohort_by_channel.parquet
cases/{case_id}/data/processed/ltv_channel.parquet
```

These are produced by `shared/pipeline/aquis002.run(case_id)`. If either file is missing, `run()` raises `MissingInputDataError`.

---

## Outputs Written

```
cases/{case_id}/outputs/aquis002/
├── 01_cohort_curves.xlsx          # Entregável 1 — retention + revenue curves by channel
├── 01_cohort_curves.pdf           # Entregável 1 — PDF export of curves
├── 02_ltv_payback.xlsx            # Entregável 2 — LTV & payback summary with benchmarks
├── 02_ltv_payback.pdf             # Entregável 2 — PDF export
├── 03_budget_matrix.pdf           # Entregável 3 — 1-page A4 landscape budget quadrant
├── 04_executive_report.pdf        # Entregável 4 — Executive report PDF ≤ 15 pages
├── 05_handoff_deck.pptx           # Entregável 5 — 75-min session deck
├── 05_handoff_deck.pdf            # Entregável 5 — PDF export of deck
└── manifest.json                  # Manifest with PII check, page count, file list
```

---

## Return Value

Returns a `DeliverableManifest` instance (see `data-model.md`). Key fields:

- `manifest.pii_check == "PASSED"` → all outputs clean
- `manifest.page_limit_e4_ok == True` → Entregável 4 within 15-page limit
- `manifest.files` → list of all generated file paths

---

## Errors

| Exception | Condition |
|-----------|-----------|
| `MissingInputDataError` | Required parquet files not found |
| `InsufficientChannelDataError` | Fewer than 3 channels have sufficient cohort data |
| `DeliverablePageLimitError` | Entregável 4 > 15 pages AND `strict_page_limit=True` |
| `PiiDetectedError` | PII found in outputs AND `strict_mode=True` |

---

## CLI Usage (for testing)

```bash
uv run python -m shared.pipeline.aquis002_deliverables \
    --case-id dp-pet-001 \
    --vertical ecommerce \
    --client-label "Petshop Demo"
```

---

## ICP Variant Differences at Runtime

| Deliverable | E-commerce behavior | B2B SaaS behavior |
|-------------|--------------------|--------------------|
| Entregável 1 Y-axis | Receita Acumulada (R$) | MRR Retention (%) |
| Entregável 2 columns | CAC, LTV-12m, LTV-24m, Payback, LTV:CAC | + NRR-12m column |
| Entregável 3 Y-axis | LTV 12 meses (R$) | NRR 12 meses (%) |
| Entregável 2 benchmark box | E-commerce thresholds | SaaS thresholds (GRR, NRR, churn) |
| Entregável 4 template | `aquis002_report_ecomm_template.md` | `aquis002_report_saas_template.md` |
