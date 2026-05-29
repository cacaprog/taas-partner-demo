# Contract: Dashboard Generator

**Feature**: 003-client-case-dashboard | **Date**: 2026-05-29

The dashboard generator is a command-line tool and importable Python module. This document defines its public interface.

---

## CLI Interface

```bash
python shared/generators/dashboard_generator.py --case-id <CASE_ID> [--output-dir <PATH>] [--dry-run]
```

### Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `--case-id` | Yes | Case identifier: `dp-pet-001`, `dp-moda-001`, or `dp-saas-001` |
| `--output-dir` | No | Override output directory (default: `cases/{case-id}/outputs/`) |
| `--dry-run` | No | Validate all inputs and render context without writing HTML |

### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success — dashboard written |
| 1 | Input validation error (missing required file, schema mismatch) |
| 2 | Gate dependency not met (Gate 4 not passed for targeted tasks) |
| 3 | Rendering error (Jinja2 / Plotly failure) |

### Output

```
cases/{case-id}/outputs/dashboard_client.html
```

---

## Python Module Interface

```python
from shared.generators.dashboard_generator import DashboardGenerator

generator = DashboardGenerator(case_id="dp-pet-001")
generator.validate_inputs()     # raises InputValidationError if required files missing
generator.check_gate_status()   # raises GateDependencyError if Gate 4 not passed
context = generator.build_context()   # returns DashboardContext TypedDict
html = generator.render(context)      # returns HTML string
generator.write(html)                 # writes to cases/{case_id}/outputs/dashboard_client.html
```

---

## Required Input Files

The generator MUST find the following files before proceeding. Missing files raise `InputValidationError`.

### Always required (all cases)

| File | Required fields |
|------|-----------------|
| `tracker/cases.yaml` | `cases[].id`, `cases[].status`, `cases[].tasks[].id`, `cases[].tasks[].status`, `cases[].tasks[].started_at`, `cases[].tasks[].deadline`, `cases[].tasks[].delivered_at` |
| `cases/{id}/qa/gate4_report.json` | `status` must be `"PASSED"` |
| `cases/{id}/outputs/dashboard_meta.json` | `last_run`, `next_scheduled_run`, `model_versions`, `data_freshness`, `score_coverage`, `records_scored` |

### Required when DIAG-001 is `ready`

| File | Used for |
|------|----------|
| `cases/{id}/qa/gate1_report.json` | Readiness verdict, risk count |
| `cases/{id}/outputs/scorecard.json` | Per-source quality scores |

### Required when RETEN-001 is `ready`

| File | Used for |
|------|----------|
| `cases/{id}/qa/gate3_report.json` | AUC-ROC, performance tier |
| `cases/{id}/qa/metrics.json` | Model metrics |
| `cases/{id}/qa/model_card.md` | Algorithm, key features |
| `cases/{id}/outputs/churn_scores.csv` | Score table records, segment counts, download payload |
| `cases/{id}/outputs/churn_history.parquet` | 12-week trend series (churn rate + MRR at risk) |
| `cases/{id}/outputs/winback_segments.csv` | Win-back pipeline segment data |

### Required when AQUIS-002 is `ready` (Pet)

| File | Used for |
|------|----------|
| `cases/{id}/outputs/channel_ranking.csv` | Top channel headline metric |
| `cases/{id}/outputs/cohort_by_channel.parquet` | Full LTV table + retention curves per channel |

### Required when AQUIS-001 is `ready` (SaaS)

| File | Used for |
|------|----------|
| `cases/{id}/qa/metrics.json` | Lead scoring metrics |
| `cases/{id}/outputs/lead_scores.csv` | Priority tier distribution |

### Required when EXPAN-001 is `ready` (Moda)

| File | Used for |
|------|----------|
| `cases/{id}/qa/metrics.json` | Segmentation metrics |
| `cases/{id}/outputs/segments_score_file.csv` | Segment distribution |

---

## Output Contract

### File

`cases/{case-id}/outputs/dashboard_client.html`

### Structural Guarantees

The generator MUST produce an HTML file that satisfies all of the following:

1. Opens in Chrome, Firefox, and Safari without JavaScript errors
2. Contains a `<section id="diag-001">` for every case
3. Contains sections for contracted tasks only (e.g., `<section id="aquis-002">` only for dp-pet-001, `<section id="expan-001">` only for dp-moda-001, `<section id="aquis-001">` only for dp-saas-001)
4. Contains a `<section id="timeline">` for all cases
5. Contains no external resource references (`http://`, `https://`, `//`) — all assets are inline
6. The Chart.js bundle is included exactly once
7. Score file download link (base64 `data:` URI) produces a valid CSV when activated
8. File size is under 5MB
9. `<canvas>` elements are present for every chart defined in the module context
10. Score table renders with pagination controls and filter chips
11. Filter state keys match the module's declared filter dimensions (tier, channel, segment, cs_owner)

### Validation Step

Before writing the file, the generator runs `DashboardValidator.validate(html)` which checks items 2–11 above using regex and file size assertions. Validation failures raise `OutputValidationError` and no file is written.

---

## Error Types

```python
class InputValidationError(Exception):
    """Required input file missing or structurally invalid."""

class GateDependencyError(Exception):
    """Gate 4 has not passed for the required tasks."""

class OutputValidationError(Exception):
    """Generated HTML failed structural validation."""
```
