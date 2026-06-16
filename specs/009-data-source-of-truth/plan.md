# Implementation Plan: Data Source of Truth & Artifact Catalog

**Branch**: `010-data-source-truth` | **Date**: 2026-06-04 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/009-data-source-of-truth/spec.md`

## Summary

Two consumers (`DashboardGenerator` via `readers/` and `ReportGenerator` via `content_maps/`) read the same pipeline artifacts through divergent code paths with no shared contract. This caused four observable failures in the 2026-06-04 session (empty DIAG-001 charts, missing segmentation dashboard, always-empty churn history/winback segments, cross-run desync).

The fix has three layers applied in dependency order: (1) unify all artifact I/O behind the existing `readers/` abstraction; (2) declare a static `data_catalog.yaml` as the authoritative artifact registry; (3) standardize the inconsistent `manifest.json` schemas that pipeline steps write. A `validate_catalog.py` tool plugged into Gate 4 closes the feedback loop computationally.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: `json`, `pathlib`, `csv`, `pandas` (already installed); `pyyaml` (needed for `validate_catalog.py` — confirm via `uv pip show pyyaml`)

**Storage**: YAML (static catalog), JSON (manifests), CSV/parquet (pipeline artifacts — not modified by this feature)

**Testing**: `uv run pytest` — existing test suite covers readers and gate validators

**Target Platform**: Linux development environment (repo-local scripts, no deployment)

**Project Type**: Internal library + CLI tools; no external API surface

**Performance Goals**: N/A — batch/one-shot execution per case run; latency not a constraint

**Constraints**:
- Must not alter any pipeline output file path or schema — consumers must continue to work on existing case data
- `read_score_records()` return type (`list[ScoreRecord]`) must remain unchanged — DashboardGenerator depends on it
- New reader functions must follow the existing `_case_dir(case_id)` pattern for path resolution

**Scale/Scope**: 3 design partner cases; 5 pipeline tasks (DIAG-001, RETEN-001, EXPAN-001, AQUIS-001, AQUIS-002); ~9 direct I/O call sites to migrate

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-checked after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Spec-First | ✅ PASS | This plan is created before any implementation |
| II. Case Isolation | ✅ PASS | All new readers are parameterized by `case_id`; catalog is read-only metadata with no cross-case mutable state |
| III. Traceability as Product | ✅ PASS | Manifest standardization and `data_catalog.yaml` directly implement this principle — artifacts are declared, not implicit |
| IV. Deliverable vs. Process | ✅ PASS | This feature is pure infrastructure; no new client-facing outputs added |
| V. Computational QA | ✅ PASS | `validate_catalog.py` is a deterministic assertion tool; integrates into Gate 4 |
| VI. Structured Feedback Loop | N/A | Not a case-completion task; no learning record required |

**Constitution verdict**: All applicable principles PASS. No violations.

## Project Structure

### Documentation (this feature)

```text
specs/009-data-source-of-truth/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
shared/generators/readers/
├── qa_readers.py          # +read_viability_json, +read_lead_scores_raw,
│                          #  +read_churn_scores_raw, +read_segments_score_csv
└── parquet_reader.py      # +read_channel_ranking_csv

shared/generators/builders/content_maps/
├── diag001_map.py         # migrate 3× open() → readers
├── reten001_map.py        # migrate open(churn_scores) + open(gate3) → readers
├── aquis001_map.py        # migrate open(lead_scores) + open(gate3) → readers
├── aquis002_map.py        # migrate pd.read_csv(channel_ranking) → reader
└── expan001_map.py        # migrate open(segments_csv) in _build_from_file → reader

shared/validators/
└── validate_catalog.py    # new: verify catalog artifacts exist + schema_version matches

tracker/
└── data_catalog.yaml      # new: authoritative artifact registry for all 5 tasks
```

## Implementation Phases

### Phase A — New Reader Functions (prerequisite for all migrations)

Add to `shared/generators/readers/qa_readers.py`:

| Function | Reads | Returns |
|----------|-------|---------|
| `read_viability_json(case_id)` | `outputs/diag001/viability.json` | `dict \| None` |
| `read_lead_scores_raw(case_id)` | `outputs/lead_scores.csv` | `list[dict]` (raw CSV rows) |
| `read_churn_scores_raw(case_id)` | `outputs/churn_scores.csv` | `list[dict]` (raw CSV rows) |
| `read_segments_score_csv(case_id)` | `outputs/segments_score_file.csv` (with _DATA_CANDIDATES fallback) | `list[dict]` |

Add to `shared/generators/readers/parquet_reader.py`:

| Function | Reads | Returns |
|----------|-------|---------|
| `read_channel_ranking_csv(case_id)` | `outputs/channel_ranking.csv` | `pd.DataFrame \| None` |

All functions follow the existing pattern: return `None`/`[]` if file not found (never raise on missing data).

### Phase B — Content Map Migrations

Exact call-site replacements:

**diag001_map.py**:
- `open(gate1_path)` → `read_gate1_report(case_id)` (already imported; add None guard)
- `open(sc_path)` → `read_scorecard_json(case_id)` (already imported; add None guard)
- `open(via_path)` → `read_viability_json(case_id)` (new; add None guard)
- Remove `import json`, `_CASES_DIR`, and the three path variables after migration

**reten001_map.py**:
- `open(churn_scores_path, newline="")` + `csv.DictReader` loop → `read_churn_scores_raw(case_id)` + iterate list
- `open(gate3_path)` inside `if gate3_path.exists():` → `read_gate3_report(case_id)` with None guard
- Remove `import csv`, `_CASES_DIR`, `churn_scores_path`, `gate3_path` path variables

**aquis001_map.py**:
- `open(lead_scores_path, newline="")` + `csv.DictReader` → `read_lead_scores_raw(case_id)`
- `open(gate3_path)` inside `if gate3_path.exists():` → `read_gate3_report(case_id)` with None guard
- Remove `import csv`, `_CASES_DIR`, path variable locals

**aquis002_map.py**:
- `pd.read_csv(channel_file)` → `read_channel_ranking_csv(case_id)`; returns `None` when missing → fall through to `_placeholder_context`
- Remove `_CASES_DIR` from module-level; `channel_file` path variable

**expan001_map.py** (`_build_from_file` method):
- `open(data_file, newline="")` + `csv.DictReader` → `read_segments_score_csv(case_id)`
- Adjust `_DATA_CANDIDATES` fallback logic: move candidate resolution into the reader function
- Remove `import csv` (if no other uses remain)

### Phase C — Data Catalog

Create `tracker/data_catalog.yaml` with the schema defined in `spec.md` §Camada 2. All 5 tasks, all known artifacts, all consumers declared.

### Phase D — Catalog Validator

Create `shared/validators/validate_catalog.py`:

```
validate_catalog(case_id, catalog_path="tracker/data_catalog.yaml") → dict
  - For each task in catalog where case has outputs:
    - Check each declared artifact path exists under cases/{case_id}/
    - Report missing artifacts as WARN (not all tasks run for all cases)
  - Return: {"status": "OK"|"WARN"|"BLOCKED", "findings": [str]}
```

Integrate into `gate4.py` `run_gate4()`: call `validate_catalog(case_id, task_id)` and append result to `checks`. A missing-artifact finding for the current `task_id` is a blocking issue; for other tasks it is a warning.

### Phase E — Manifest Standardization

Standardize `manifest.json` for tasks that currently write inconsistent schemas:
- **aquis002**: `files: [str]` → `artifacts: [{role, path, size_bytes}]`
- **diag001**: `files: {name: abs_path}` → `artifacts: [{role, path, size_bytes}]`
- **aquis001**: `entries: [{path, size_bytes, ...}]` → `artifacts: [{role, path, size_bytes}]`

Add to all manifests: `task_id`, `schema_version`, `gate_status` fields.

Tasks that don't yet write a manifest (reten001, expan001): write one at the end of `run()`.

## Complexity Tracking

No constitution violations. No complexity justification required.
