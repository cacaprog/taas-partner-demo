# Data Model: AQUIS-001 Output Template Pipeline

**Phase**: 1 | **Date**: 2026-06-02 | **Plan**: [plan.md](plan.md)

---

## Core Dataclasses (`aquis001_models.py`)

### `EngagementConfig`

Carries case-level metadata through all builders. Identical structure to `aquis002_models.EngagementConfig`.

```python
@dataclass
class EngagementConfig:
    case_id: str           # e.g., "dp-saas-001"
    icp: str               # "saas" | "ecommerce"
    analyst: str           # e.g., "Conectivo"
    client_label: str      # e.g., "Demo SaaS Co."
    engagement_date: str   # ISO date string, e.g., "2026-06-02"
```

### `VerticalConfig`

Returned by `aquis001_vertical_config.get_config(icp)`. Encapsulates all ICP-specific settings.

```python
@dataclass
class VerticalConfig:
    icp: str
    report_template_path: Path
    icp_score_columns: list[str]      # ICP-specific columns to add to score file
    auc_threshold: float              # 0.72 for SaaS, 0.70 for ecommerce
    precision_threshold: float        # 0.60 for both
    integration_context: str          # "SDR/AE workflow" | "ESP/CRM workflow"
    feature_labels: dict[str, str]    # raw feature name → Portuguese label
    approach_overrides: dict[tuple, str]   # (tier, feature) → approach string
    approach_defaults: dict[str, str]      # tier → default approach string
    avg_deal_value_brl: float         # for MRR/revenue impact estimate
    conversion_delta: float           # estimated uplift from scoring
```

### `ManifestEntry`

```python
@dataclass
class ManifestEntry:
    path: str              # relative to case root
    size_bytes: int
    pii_clean: bool
    page_count: int | None    # None if not a PDF or if pandoc unavailable
    gate_pass: bool | None    # None if not applicable
```

### `DeliverableManifest`

```python
@dataclass
class DeliverableManifest:
    case_id: str
    icp: str
    generated_at: str      # ISO datetime
    entries: list[ManifestEntry]
```

### Exception types

```python
class MissingInputDataError(Exception):
    """Raised when a required input file (lead_scores.csv, aquis001_shap.parquet,
    aquis001_metrics.json) is absent before deliverables generation."""

class PIIViolationError(Exception):
    """Raised (optional — can be warning) when pii_checker detects a PII hit
    in a non-exempt output file."""
```

---

## Input Data Schemas

### `lead_scores.csv` (produced by `aquis001.py`)

| Column | Type | Description |
|--------|------|-------------|
| `lead_id` | str | Unique lead identifier (may be hashed SHA-256 in analytic copy) |
| `company_name` | str | Company name (present if available in source) |
| `email` | str | **STRIPPED** before writing `01_score_file.csv` |
| `lead_source` | str | CRM lead source field |
| `lead_score` | float | Propensity score 0.0–1.0 |
| `priority_tier` | str | hot / warm / nurture / suppress |
| `model_version` | str | e.g., "aquis001-v1" |
| `score_date` | str | ISO date |

### `aquis001_shap.parquet` (produced by modified `aquis001.py`)

| Column | Type | Description |
|--------|------|-------------|
| `lead_id` | str | Foreign key to `lead_scores.csv` |
| `demo_requested` | float | SHAP value for this feature (positive = pushes toward conversion) |
| `pricing_visits_high` | float | SHAP value |
| `email_clicks_high` | float | SHAP value |
| `company_size_fit` | float | SHAP value |
| `free_trial_active` | float | SHAP value |
| `engagement_score` | float | SHAP value |
| `lead_source_enc` | float | SHAP value |
| `company_size_enc` | float | SHAP value |
| *(additional features as present)* | float | SHAP value |

One row per lead. Column set matches `num_feature_cols` from `aquis001.py` feature engineering step.

### `aquis001_metrics.json` (produced by `aquis001.py`)

```json
{
  "auc_roc": 0.7312,
  "ks_statistic": 0.3241,
  "brier_score": 0.0812,
  "precision_top20": 0.6100,
  "lift_decile1": 2.34
}
```

---

## Output Data Schema

### `01_score_file.csv` (produced by `aquis001_score_enricher.py`)

All columns from `lead_scores.csv` (minus `email`) plus:

| Column | Type | Description | PII exempt? |
|--------|------|-------------|-------------|
| `contact_name` | str | From `leads.csv` if available | ✅ yes (SDR operational) |
| `company_name` | str | From `lead_scores.csv` | ✅ yes (SDR operational) |
| `contact_title` | str | From `leads.csv` (SaaS only) | ✅ yes |
| `company_size` | str | SMB / Mid-Market (SaaS) | no |
| `vertical` | str | Industry sector (SaaS) | no |
| `referral_flag` | bool | Came from subscriber referral (E-commerce) | no |
| `trial_completed` | bool | Completed trial period (E-commerce) | no |
| `days_in_base` | int | Days since CRM entry (E-commerce) | no |
| `top_factor_1` | str | Portuguese label of top SHAP feature | no |
| `top_factor_2` | str | Portuguese label of 2nd SHAP feature | no |
| `top_factor_3` | str | Portuguese label of 3rd SHAP feature | no |
| `recommended_approach` | str | Templated SDR action string | no |
| `suggested_sla` | str | e.g., "Contato em até 2 horas" | no |

**Note**: `email` is always stripped. `contact_name`, `company_name`, `contact_title` are allowed in this file (operational data for SDR) but must NOT appear in `02_`, `03_`, or `04_` outputs.

---

## State Transitions

The pipeline is a linear DAG with no branching state:

```
aquis001.py (ML training)
    ↓ writes
lead_scores.csv + aquis001_shap.parquet + aquis001_metrics.json
    ↓ consumed by
aquis001_deliverables.py (orchestrator)
    ├── aquis001_score_enricher  → 01_score_file.csv
    ├── aquis001_feature_analysis → 02_feature_analysis.md → .pdf
    ├── aquis001_integration_doc  → 03_integration_doc.md → .pdf
    ├── aquis001_executive_report → 04_executive_report.md → .pdf
    └── aquis001_pii_checker     → pii_clean: bool per file
                                 → manifest.json
```

No intermediate parquet files are written by the deliverables layer — all computation is in-memory per builder call.

---

## Validation Rules

| Rule | Where enforced |
|------|---------------|
| All 5 required input files present | `aquis001_deliverables.py` pre-flight check |
| `lead_id` present in both score CSV and SHAP parquet | `aquis001_score_enricher.py` merge step |
| `top_factor_1/2/3` never empty | enricher: fallback to `action_tier` label if SHAP parquet absent |
| No email pattern in PDF/MD outputs | `aquis001_pii_checker.py` |
| No CPF pattern in any output | `aquis001_pii_checker.py` |
| `03_integration_doc.pdf` exactly 1 page | `aquis001_integration_doc.py` post-pandoc assertion |
| `02_feature_analysis.pdf` ≤ 10 pages | `aquis001_feature_analysis.py` post-pandoc assertion |
| `04_executive_report.pdf` ≤ 10 pages | `aquis001_executive_report.py` post-pandoc assertion |
| AUC-ROC ≥ threshold (0.72 SaaS, 0.70 ecomm) | `aquis001_executive_report.py` gate check → `gate_pass` in manifest |
