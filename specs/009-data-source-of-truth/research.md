# Research: Data Source of Truth & Artifact Catalog

**Phase**: 0 — Outline & Research  
**Date**: 2026-06-04  
**Status**: Complete — no unresolved clarifications

## Context

The spec was authored with direct codebase knowledge from the 2026-06-04 debugging session. The four observed failures provided concrete, reproducible evidence for each root cause. No speculative decisions remain; all choices below are grounded in the current codebase state.

---

## Decision 1: New Reader Function Placement

**Decision**: New raw-row CSV readers go in `qa_readers.py`; new DataFrame reader goes in `parquet_reader.py`.

**Rationale**: `qa_readers.py` already owns JSON and score-record readers that read from `qa/` and `outputs/`. Adding `read_viability_json`, `read_lead_scores_raw`, `read_churn_scores_raw`, and `read_segments_score_csv` is consistent with its existing responsibility. `parquet_reader.py` owns DataFrame-returning readers (it already has `read_cohort_by_channel` which merges parquet + CSV); `read_channel_ranking_csv` returns a plain DataFrame and fits naturally there.

**Alternatives considered**:
- New file `csv_readers.py`: rejected — adds a module for thin wrappers that belong with existing readers
- Put `read_channel_ranking_csv` in `qa_readers.py`: possible, but `parquet_reader.py` already merges `channel_ranking.csv` in `read_cohort_by_channel`; keeping channel-related logic together is cleaner

---

## Decision 2: `read_churn_scores_raw` vs. adapting `read_score_records`

**Decision**: Create `read_churn_scores_raw(case_id) → list[dict]` returning raw CSV rows, separate from the existing `read_score_records(case_id) → list[ScoreRecord]`.

**Rationale**: `reten001_map.py` needs raw dict access for fields not in `ScoreRecord` (`score_date`, `days_until_renewal` — note: `ScoreRecord` stores `days_to_renewal` but not `score_date`). Rather than adding `score_date` to `ScoreRecord` and touching DashboardGenerator's data model, a raw reader isolates the change. Both functions coexist: DashboardGenerator uses the typed `ScoreRecord` reader; content map uses the raw reader.

**Alternatives considered**:
- Add `score_date` to `ScoreRecord`: technically correct but expands the model surface for a field only one consumer needs
- Reuse `read_score_records` + derive `score_date` separately: awkward two-call pattern in the content map

---

## Decision 3: Catalog Validator Failure Semantics

**Decision**: Missing artifact for the *current task_id* → blocking Gate 4 failure. Missing artifact for *other task_ids* → warning only.

**Rationale**: Gate 4 is task-scoped. A case may only have run DIAG-001 and RETEN-001; AQUIS artifacts may legitimately be absent. Blocking Gate 4 for unrelated task artifacts would create false failures for partial-run cases.

**Alternatives considered**:
- Block on any missing artifact: too strict for valid partial-run scenarios
- Warn-only for all missing: too lenient — won't catch a case where the current task forgot to write its own artifact

---

## Decision 4: Manifest Standardization Scope

**Decision**: Standardize manifest schema for DIAG-001, AQUIS-001, AQUIS-002 (currently inconsistent). Add new manifests for RETEN-001 and EXPAN-001 (currently missing).

**Rationale**: Confirmed inconsistency from live case data:
- `aquis002/manifest.json`: `files: ["filename.xlsx", ...]` (list of strings — no paths, no roles)
- `diag001/manifest.json`: `files: {"name": "absolute/path"}` (dict — no roles, absolute paths)
- `aquis001/manifest.json`: `entries: [{path, size_bytes, pii_clean, ...}]` (structured but different key)

All three must converge to: `artifacts: [{role, path, size_bytes}]` with `task_id`, `schema_version`, `gate_status` top-level fields.

**Alternatives considered**:
- Leave existing manifests as-is and only add new ones: rejected — validate_catalog reads the manifest to cross-check schema_version; a reader must know which format to expect

---

## Decision 5: `_DATA_CANDIDATES` Fallback Logic

**Decision**: Move `_DATA_CANDIDATES` list from `expan001_map.py` into `read_segments_score_csv(case_id)` in `qa_readers.py`.

**Rationale**: The fallback list is an artifact-discovery detail that belongs in the reader, not the consumer. The content map should call `read_segments_score_csv(case_id)` and get either data or an empty list — it should not need to know about multiple possible filenames.

**Alternatives considered**:
- Keep `_DATA_CANDIDATES` in the content map and pass the discovered path to a reader: still leaks path-resolution logic into the consumer

---

## No-Decision Items (resolved by existing constraints)

- **pyyaml dependency**: `validate_catalog.py` will use `yaml.safe_load`. Confirm `pyyaml` is available: `uv pip show pyyaml`. If absent: `uv pip install pyyaml`.
- **CLAUDE.md update**: Point to `specs/009-data-source-of-truth/plan.md` at completion.
- **No new test files needed for Phase A/B**: existing `uv run pytest` coverage on readers and content maps will verify regressions. New functions get coverage via the content map integration paths.
