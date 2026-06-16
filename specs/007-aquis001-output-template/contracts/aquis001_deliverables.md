# Interface Contract: `aquis001_deliverables` Pipeline

**Version**: 1.0.0 | **Date**: 2026-06-02 | **Plan**: [plan.md](../plan.md)

---

## Module: `shared.pipeline.aquis001_deliverables`

### CLI Interface

```
uv run python -m shared.pipeline.aquis001_deliverables \
  --case <CASE_ID> \
  --icp <saas|ecommerce> \
  [--client <CLIENT_LABEL>] \
  [--analyst <ANALYST_NAME>] \
  [--date <YYYY-MM-DD>]
```

| Argument | Required | Default | Description |
|----------|----------|---------|-------------|
| `--case` | ✅ | — | Case ID matching `cases/{case-id}/` directory |
| `--icp` | ✅ | — | `saas` or `ecommerce` — selects vertical config and templates |
| `--client` | ❌ | `"Cliente"` | Client label for report headers |
| `--analyst` | ❌ | `"Conectivo"` | Analyst name for report headers |
| `--date` | ❌ | today (ISO) | Engagement date for report headers |

### Exit codes

| Code | Meaning |
|------|---------|
| `0` | All deliverables generated successfully; `pii_clean: true` for all files |
| `1` | `MissingInputDataError` — required input file absent; run `aquis001.py` first |
| `2` | PII violation detected in a non-exempt output (hard failure mode) |
| `3` | Pandoc unavailable — Markdown files produced but PDFs skipped; manifest records `page_count: null` |

### Preconditions (checked at startup)

The following files must exist before the pipeline runs:

```
cases/{case-id}/outputs/lead_scores.csv
cases/{case-id}/data/processed/aquis001_shap.parquet
cases/{case-id}/qa/aquis001_metrics.json
```

If any file is absent → `MissingInputDataError` with explicit message naming the missing file.

---

## Module: `shared.generators.builders.aquis001_score_enricher`

### `build(config: EngagementConfig, vconfig: VerticalConfig, case_root: Path, output_dir: Path) -> Path`

Produces `output_dir/01_score_file.csv`.

**Inputs consumed**:
- `{case_root}/outputs/lead_scores.csv`
- `{case_root}/data/processed/aquis001_shap.parquet`
- `{case_root}/data/raw/leads.csv` (for ICP-specific columns; optional)

**Returns**: Path to `01_score_file.csv`

**Raises**: `MissingInputDataError` if `lead_scores.csv` absent.

---

## Module: `shared.generators.builders.aquis001_feature_analysis`

### `build(config: EngagementConfig, vconfig: VerticalConfig, case_root: Path, output_dir: Path) -> tuple[Path, Path]`

Produces `output_dir/02_feature_analysis.md` and `output_dir/02_feature_analysis.pdf`.

**Inputs consumed**:
- `{case_root}/data/processed/aquis001_shap.parquet`
- `{case_root}/data/raw/leads.csv`
- `{case_root}/spec/input-contract.md` (optional — MQL gap section)

**Returns**: `(md_path, pdf_path)`. `pdf_path` may be `None` if pandoc unavailable.

**Post-condition**: `pdf_path` page count ≤ 10 (asserted via `count_pages`).

---

## Module: `shared.generators.builders.aquis001_integration_doc`

### `build(config: EngagementConfig, vconfig: VerticalConfig, output_dir: Path) -> tuple[Path, Path]`

Produces `output_dir/03_integration_doc.md` and `output_dir/03_integration_doc.pdf`.

**Inputs consumed**: vertical config only (no case data files).

**Returns**: `(md_path, pdf_path)`. `pdf_path` may be `None` if pandoc unavailable.

**Post-condition**: `pdf_path` page count == 1 (asserted via `count_pages`).

---

## Module: `shared.generators.builders.aquis001_executive_report`

### `build(config: EngagementConfig, vconfig: VerticalConfig, case_root: Path, output_dir: Path) -> tuple[Path, Path, bool]`

Produces `output_dir/04_executive_report.md` and `output_dir/04_executive_report.pdf`.

**Inputs consumed**:
- `{case_root}/qa/aquis001_metrics.json`
- `{output_dir}/01_score_file.csv` (must be built first)
- ICP-specific Markdown template from `shared/templates/`

**Returns**: `(md_path, pdf_path, gate_pass)`. `gate_pass` is `True` if `auc_roc >= vconfig.auc_threshold`.

**Post-condition**: `pdf_path` page count ≤ 10 (asserted via `count_pages`).

---

## Module: `shared.generators.builders.aquis001_pii_checker`

### `check(file_path: Path, exempt_columns: list[str] | None = None) -> bool`

Returns `True` if no PII patterns found.

**Patterns checked**:
- Email: `[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}`
- CPF: `\d{3}\.\d{3}\.\d{3}-\d{2}`
- Phone: `\(\d{2}\)\s?\d{4,5}-\d{4}`

**Exempt columns** (CSV only): when checking `01_score_file.csv`, pass `exempt_columns=["contact_name", "company_name", "contact_title"]`. These columns are skipped during PII scan.

---

## Module: `shared.generators.builders.aquis001_vertical_config`

### `get_config(icp: str) -> VerticalConfig`

| `icp` value | Returns |
|-------------|---------|
| `"saas"` | SaaS config: AUC threshold 0.72, SaaS column set, SaaS templates |
| `"ecommerce"` | E-commerce config: AUC threshold 0.70, E-commerce column set, E-commerce templates |
| anything else | `ValueError: unknown ICP variant` |

---

## Manifest Contract (`manifest.json`)

```json
{
  "case_id": "dp-saas-001",
  "icp": "saas",
  "generated_at": "2026-06-02T14:30:00",
  "entries": [
    {
      "path": "cases/dp-saas-001/outputs/aquis001/01_score_file.csv",
      "size_bytes": 48320,
      "pii_clean": true,
      "page_count": null,
      "gate_pass": null
    },
    {
      "path": "cases/dp-saas-001/outputs/aquis001/02_feature_analysis.pdf",
      "size_bytes": 182400,
      "pii_clean": true,
      "page_count": 6,
      "gate_pass": null
    },
    {
      "path": "cases/dp-saas-001/outputs/aquis001/03_integration_doc.pdf",
      "size_bytes": 64000,
      "pii_clean": true,
      "page_count": 1,
      "gate_pass": null
    },
    {
      "path": "cases/dp-saas-001/outputs/aquis001/04_executive_report.pdf",
      "size_bytes": 216000,
      "pii_clean": true,
      "page_count": 8,
      "gate_pass": true
    }
  ]
}
```
