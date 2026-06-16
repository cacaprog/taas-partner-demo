# Data Model: Universal Output Template — TaaS Catalog Reports

**Date**: 2026-06-02  
**Feature**: `008-output-template-design`  
**Source**: `shared/generators/report_models.py` (to be created)

---

## Entity Hierarchy

```
ReportContext
├── PanelVerdict
│   ├── headline: str
│   └── metrics: list[MetricBox]  (3–4 items)
│       ├── label: str
│       ├── value: str
│       └── accent: Literal["blue", "amber", "gray", "neutral"]
├── PanelInsights
│   ├── block_a: InsightBlockA
│   │   ├── gap_description: str
│   │   └── impact_description: str
│   └── block_b: InsightBlockB
│       ├── predictors: list[PredictorBar]  (max 3)
│       │   ├── label: str
│       │   └── relative_importance: float  (0.0–1.0)
│       ├── performance_items: list[PerformanceItem]
│       │   ├── label: str
│       │   ├── value: str
│       │   └── benchmark: str | None
│       └── calibration_note: str | None  (E-commerce only)
├── PanelActions
│   └── rows: list[ActionRow]  (max 4)
│       ├── tier_label: str
│       ├── count: int | None
│       ├── role: str
│       ├── action: str
│       ├── deadline: str
│       ├── urgency_tag: str | None
│       ├── color_tier: Literal["blue", "amber", "gray"]
│       └── automation_restriction: bool
└── PanelData
    ├── record_count: int
    ├── record_type: str
    ├── integration_target: str
    ├── model_date: str
    ├── lgpd_note: str
    └── buttons: list[DownloadButton]  (max 4)
        ├── label: str
        ├── action: str
        └── is_primary: bool
```

---

## Validation Rules

| Entity | Field | Rule |
|---|---|---|
| `ReportContext` | `icp` | Must be `"b2b_saas"` or `"ecommerce"` |
| `PanelVerdict` | `metrics` | Length must be 3 or 4 |
| `MetricBox` | `label` | Max 4 words |
| `PanelActions` | `rows` | Length must be 1–4 |
| `ActionRow` | `color_tier` | Exactly one `"blue"`, zero or one `"amber"`, rest `"gray"` |
| `PanelData` | `buttons` | Length must be 1–4; exactly one `is_primary=True` |
| `InsightBlockB` | `predictors` | Length must be 0–3 |
| `PanelVerdict` | `headline` | Must match formula: two sentence pattern ending with period |

---

## ICP-Specific Rules Applied by IcpAdapter

### B2B SaaS transforms

| Field | Rule |
|---|---|
| All `MetricBox.value` with monetary values | Formatted as MRR (e.g., `"R$ 38.400/mês"`) |
| `ReportContext` body text containing unit | Replace "cliente" → "conta" |
| `ActionRow` for Mid-Market / Enterprise segments | `automation_restriction = True` |
| `ActionRow.urgency_tag` | Set to `"Renovação ≤ X dias"` when `days_until_renewal` is critical |
| `InsightBlockB.performance_items` for RETEN/EXPAN | NRR and GRR always present |

### E-commerce transforms

| Field | Rule |
|---|---|
| All `MetricBox.value` with monetary values | Formatted as LTV or receita (never MRR) |
| `ReportContext` body text containing unit | Replace "conta" → "cliente" |
| RFM segment labels | Full names: Champions, Loyal Customers, At Risk, Hibernating, Lost |
| `InsightBlockB.calibration_note` | Set when vertical purchase cycle is relevant |
| `ActionRow` with subscriber relevance | Note `is_subscriber` status |

---

## State Transitions

A `ReportContext` passes through three states in the rendering pipeline:

```
Raw (from content map)
    ↓ IcpAdapter.apply()
ICP-adapted (labels/values transformed)
    ↓ ReportValidator.validate()
Validated (assertions pass)
    ↓ Jinja2 render()
HTML / PDF output
```

Any validation failure at the second step raises `OutputValidationError` and blocks output generation.

---

## Relationship to Existing Models

The new `report_models.py` is independent of the existing `models.py` (`InsightMetric`, `TaskSection`, etc.). The two model sets coexist — the existing models serve the `DashboardGenerator` path; the new models serve the `ReportGenerator` path. Content map modules in `builders/content_maps/` read from the same pipeline artifacts (score files, parquet, QA reports) that the existing `TaskSectionBuilder` reads from.
