# Data Model: Data Source of Truth & Artifact Catalog

**Phase**: 1 — Design  
**Date**: 2026-06-04

This feature introduces two new structured data formats (the catalog and the unified manifest) and four new reader function signatures. No database schema changes. No new Pydantic/dataclass models required — the catalog and manifests are file-based YAML/JSON.

---

## 1. Data Catalog (`tracker/data_catalog.yaml`)

### Schema

```yaml
tasks:
  <TASK_ID>:                    # e.g. "DIAG-001"
    pipeline: <str>             # relative path to pipeline script
    artifacts:
      - role: <str>             # logical name (e.g. "scorecard_full") — stable identifier
        path: <str>             # path relative to cases/{case_id}/ (e.g. "outputs/scorecard.json")
        schema_version: <str>   # semver string (e.g. "1.0")
        consumers:              # which generators read this artifact
          - dashboard           # DashboardGenerator (via readers/)
          - report              # ReportGenerator (via content_maps/)
```

### Constraints

- `role` must be unique within a task's artifact list
- `path` is case-relative (never absolute); always prefixed with `outputs/` or `qa/`
- `schema_version` bumps on any breaking field addition or removal in the artifact's data
- `consumers` is an open enum: `[dashboard, report]` are the two current consumers

### Full catalog (all 5 tasks)

| Task | Role | Path | Consumers |
|------|------|------|-----------|
| DIAG-001 | scorecard_summary | outputs/scorecard.json | dashboard, report |
| DIAG-001 | scorecard_full | outputs/diag001/scorecard_full.json | dashboard |
| DIAG-001 | gate1_report | qa/gate1_report.json | dashboard, report |
| DIAG-001 | viability | outputs/diag001/viability.json | report |
| RETEN-001 | churn_scores | outputs/churn_scores.csv | dashboard, report |
| RETEN-001 | churn_history | outputs/churn_history.parquet | dashboard |
| RETEN-001 | winback_segments | outputs/winback_segments.csv | dashboard |
| RETEN-001 | gate3_report | qa/gate3_report.json | dashboard, report |
| EXPAN-001 | segments_score | outputs/segments_score_file.csv | dashboard, report |
| EXPAN-001 | segmentation_dashboard | outputs/dashboard_segments.html | dashboard |
| AQUIS-001 | lead_scores | outputs/lead_scores.csv | dashboard, report |
| AQUIS-001 | gate3_report | qa/gate3_report.json | report |
| AQUIS-002 | channel_ranking | outputs/channel_ranking.csv | dashboard, report |
| AQUIS-002 | budget_memo | outputs/budget_reallocation_memo.md | dashboard |

---

## 2. Standardized Artifact Manifest (`outputs/{task_id_lower}/manifest.json`)

### Schema

```json
{
  "case_id":         "<str>",
  "task_id":         "<str>",
  "schema_version":  "<str>",
  "generated_at":    "<ISO8601 datetime>",
  "gate_status": {
    "gate3": "<PASSED|PASSED_WITH_WARNINGS|BLOCKED|N/A>",
    "gate4": "<PASSED|PASSED_WITH_WARNINGS|BLOCKED|N/A>"
  },
  "artifacts": [
    {
      "role":       "<str>",   // matches role in data_catalog.yaml
      "path":       "<str>",   // case-relative path (same as catalog)
      "size_bytes": <int>
    }
  ]
}
```

### Migration map (existing → standard)

| Task | Current `files` key | Current structure | Migrated to |
|------|---------------------|-------------------|-------------|
| DIAG-001 | `"files"` | `{name: abs_path}` | `"artifacts": [{role, path, size_bytes}]` |
| AQUIS-001 | `"entries"` | `[{path, size_bytes, pii_clean, gate_pass}]` | `"artifacts": [{role, path, size_bytes}]` |
| AQUIS-002 | `"files"` | `["filename.xlsx", ...]` | `"artifacts": [{role, path, size_bytes}]` |
| RETEN-001 | *(missing)* | — | New manifest added to pipeline |
| EXPAN-001 | *(missing)* | — | New manifest added to pipeline |

Fields dropped during migration: `pii_check`, `pii_detections`, `pii_check_passed`, `gate1_status`, `exception_flags` (all moved to `gate_status` or no longer needed in manifest — gate reports are the authoritative gate source).

---

## 3. Reader Function Signatures

### Additions to `shared/generators/readers/qa_readers.py`

```python
def read_viability_json(case_id: str) -> dict | None:
    """Read outputs/diag001/viability.json. Returns None if absent."""

def read_lead_scores_raw(case_id: str) -> list[dict]:
    """Read outputs/lead_scores.csv as raw dict rows. Returns [] if absent."""

def read_churn_scores_raw(case_id: str) -> list[dict]:
    """Read outputs/churn_scores.csv as raw dict rows. Returns [] if absent."""

def read_segments_score_csv(case_id: str) -> list[dict]:
    """Find first existing candidate in _DATA_CANDIDATES and read as raw dict rows.
    Returns [] if none found. Candidates: segments_score_file.csv, rfm_segments.csv,
    segment_scores.csv, expan001_segments.csv."""
```

### Addition to `shared/generators/readers/parquet_reader.py`

```python
def read_channel_ranking_csv(case_id: str) -> pd.DataFrame | None:
    """Read outputs/channel_ranking.csv. Returns None if absent."""
```

### Unchanged (DashboardGenerator contracts — do not modify)

```python
# qa_readers.py
def read_gate1_report(case_id: str) -> dict | None: ...
def read_gate3_report(case_id: str) -> dict | None: ...
def read_gate4_report(case_id: str) -> dict | None: ...
def read_metrics_json(case_id: str) -> dict | None: ...
def read_scorecard_json(case_id: str) -> dict | None: ...
def read_scorecard_full_json(case_id: str) -> dict | None: ...
def read_score_records(case_id: str) -> list[ScoreRecord]: ...

# parquet_reader.py
def read_churn_history(case_id: str) -> list[TrendPoint]: ...
def read_cohort_by_channel(case_id: str) -> list[CohortChannel]: ...
```

---

## 4. `validate_catalog` Return Schema

```python
def validate_catalog(
    case_id: str,
    task_id: str,
    catalog_path: str = "tracker/data_catalog.yaml"
) -> dict:
    """
    Returns:
      {
        "status": "OK" | "WARN" | "BLOCKED",
        "findings": ["MISSING: outputs/churn_scores.csv (role: churn_scores)", ...]
      }
    """
```

**Status semantics**:
- `OK`: all artifacts for `task_id` present
- `WARN`: artifacts for *other* tasks in catalog are missing (partial-run case — expected)
- `BLOCKED`: one or more artifacts for `task_id` itself are missing

---

## 5. Entity Relationships

```
DataCatalog
  └─ TaskCatalogEntry [1..*]
        ├─ task_id: str
        ├─ pipeline: str
        └─ ArtifactEntry [1..*]
              ├─ role: str (PK within task)
              ├─ path: str (case-relative)
              ├─ schema_version: str
              └─ consumers: list[str]

ManifestDocument
  ├─ case_id: str
  ├─ task_id: str
  ├─ schema_version: str
  ├─ generated_at: datetime
  ├─ gate_status: dict
  └─ ManifestArtifact [1..*]
        ├─ role: str           ← FK to ArtifactEntry.role
        ├─ path: str           ← must match ArtifactEntry.path
        └─ size_bytes: int
```

`validate_catalog` cross-references `ArtifactEntry.path` against the filesystem under `cases/{case_id}/` and optionally cross-checks `ManifestDocument.schema_version` against `ArtifactEntry.schema_version` when a manifest is present.
