# Tasks: Data Source of Truth & Artifact Catalog

**Input**: Design documents from `specs/009-data-source-of-truth/`

**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅

**No tests phase** — no TDD requested. Existing `uv run pytest` suite validates regressions.

**Organization**: Three user stories, each independently completable and verifiable.

- **US1**: Unified reader layer — all content_maps go through `readers/`
- **US2**: Data catalog + validator — single source of truth declared and enforced in Gate 4
- **US3**: Standardized manifests — consistent per-run artifact inventory across all tasks

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies on in-progress tasks)
- **[Story]**: Which user story this task belongs to

---

## Phase 1: Setup

**Purpose**: Confirm environment prerequisites and working directory before any implementation.

- [x] T001 Verify `pyyaml` is installed: run `uv pip show pyyaml`; if absent run `uv pip install pyyaml`
- [x] T002 Confirm `shared/validators/__init__.py` exists and exports nothing (empty is fine)

**Checkpoint**: Environment ready — implementation can begin.

---

## Phase 2: Foundational — New Reader Functions

**Purpose**: The five new reader functions that ALL content map migrations in Phase 3 depend on.

**⚠️ CRITICAL**: Phase 3 tasks T008–T012 cannot start until this phase is complete.

- [x] T003 [P] Add `read_viability_json(case_id: str) -> dict | None` to `shared/generators/readers/qa_readers.py` — reads `outputs/diag001/viability.json`; returns `None` if absent; follow `_read_json` pattern already in the file
- [x] T004 [P] Add `read_lead_scores_raw(case_id: str) -> list[dict]` to `shared/generators/readers/qa_readers.py` — reads `outputs/lead_scores.csv` with `csv.DictReader`; returns `[]` if absent
- [x] T005 [P] Add `read_churn_scores_raw(case_id: str) -> list[dict]` to `shared/generators/readers/qa_readers.py` — reads `outputs/churn_scores.csv` with `csv.DictReader`; returns `[]` if absent
- [x] T006 [P] Add `read_segments_score_csv(case_id: str) -> list[dict]` to `shared/generators/readers/qa_readers.py` — tries candidates `["segments_score_file.csv", "rfm_segments.csv", "segment_scores.csv", "expan001_segments.csv"]` under `outputs/`; reads the first found with `csv.DictReader`; returns `[]` if none found
- [x] T007 [P] Add `read_channel_ranking_csv(case_id: str) -> pd.DataFrame | None` to `shared/generators/readers/parquet_reader.py` — reads `outputs/channel_ranking.csv`; returns `None` if absent; mirrors existing `pd.read_csv` pattern in `read_cohort_by_channel`

**Checkpoint**: Run `uv run python -c "from shared.generators.readers.qa_readers import read_viability_json, read_lead_scores_raw, read_churn_scores_raw, read_segments_score_csv; from shared.generators.readers.parquet_reader import read_channel_ranking_csv; print('readers OK')"` — must print `readers OK` without error.

---

## Phase 3: User Story 1 — Unified Reader Layer (Priority: P1) 🎯 MVP

**Goal**: Zero `open()` / `csv.DictReader` / `pd.read_csv` direct calls in any content_map. Every artifact read goes through `shared/generators/readers/`.

**Independent Test**: Run `grep -rn "open(" shared/generators/builders/content_maps/` — must return only function definitions (`def build`, etc.), never a file open for reading. Also run `uv run pytest` with no new failures.

### Implementation

- [x] T008 [P] [US1] Migrate `shared/generators/builders/content_maps/diag001_map.py`: replace `open(gate1_path)` → `read_gate1_report(case_id)`, `open(sc_path)` → `read_scorecard_json(case_id)`, `open(via_path)` → `read_viability_json(case_id)`; add `None` guards for each; import the new function; remove `import json`, `_CASES_DIR`, and the three path variable locals
- [x] T009 [P] [US1] Migrate `shared/generators/builders/content_maps/reten001_map.py`: replace `open(churn_scores_path, newline="")` + `csv.DictReader` loop → `read_churn_scores_raw(case_id)` + iterate list; replace `open(gate3_path)` inside `if gate3_path.exists():` → `read_gate3_report(case_id)` with `None` guard; remove `import csv`, `_CASES_DIR`, `churn_scores_path`, `gate3_path` locals
- [x] T010 [P] [US1] Migrate `shared/generators/builders/content_maps/aquis001_map.py`: replace `open(lead_scores_path, newline="")` + `csv.DictReader` → `read_lead_scores_raw(case_id)`; replace `open(gate3_path)` inside `if gate3_path.exists():` → `read_gate3_report(case_id)` with `None` guard; remove `import csv`, `_CASES_DIR`, path locals
- [x] T011 [P] [US1] Migrate `shared/generators/builders/content_maps/aquis002_map.py`: replace `pd.read_csv(channel_file)` → `read_channel_ranking_csv(case_id)` (returns `pd.DataFrame | None`); when result is `None` fall through to `self._placeholder_context(case_id)`; remove module-level `_CASES_DIR`, `channel_file` path; add import of `read_channel_ranking_csv`
- [x] T012 [P] [US1] Migrate `shared/generators/builders/content_maps/expan001_map.py`: in `_build_from_file`, replace `open(data_file, newline="")` + `csv.DictReader` → `read_segments_score_csv(case_id)`; move `_DATA_CANDIDATES` discovery logic out of `build()` into the reader (T006); update `build()` to call reader and go to placeholder if result is `[]`; remove `import csv` if no other uses

**Checkpoint**: `grep -rn "open(" shared/generators/builders/content_maps/` shows no file-read opens. Run `uv run pytest` — no regressions.

---

## Phase 4: User Story 2 — Data Catalog + Validator (Priority: P2)

**Goal**: `tracker/data_catalog.yaml` is the authoritative source of what each task produces. `validate_catalog.py` asserts its truth at Gate 4.

**Independent Test**: Run `uv run python -c "from shared.validators.validate_catalog import validate_catalog; r = validate_catalog('dp-saas-001', 'AQUIS-001'); print(r['status'])"` — must return `OK` or `WARN` (not an exception). Then run `uv run python -c "from shared.validators.gate4 import run_gate4; r = run_gate4('dp-saas-001', 'AQUIS-001'); print(r['status'])"` — Gate 4 must include a `validate_catalog` check entry.

### Implementation

- [x] T013 [US2] Create `tracker/data_catalog.yaml` with the full catalog from `data-model.md` §1 — all 5 tasks, 14 artifacts, all `role`, `path`, `schema_version`, and `consumers` fields; no task or artifact may be omitted
- [x] T014 [US2] Create `shared/validators/validate_catalog.py` implementing `validate_catalog(case_id: str, task_id: str, catalog_path: str = "tracker/data_catalog.yaml") -> dict` — loads YAML with `yaml.safe_load`; for each artifact in the current `task_id`: checks `cases/{case_id}/{path}` exists → `BLOCKED` if missing; for other tasks: checks presence → `WARN` if missing; returns `{"status": "OK"|"WARN"|"BLOCKED", "findings": [str]}`
- [x] T015 [US2] Plug `validate_catalog` into `shared/validators/gate4.py` `run_gate4()`: import `validate_catalog`; call `validate_catalog(case_id, task_id)` after existing checks; append result dict with `name="catalog_validation"` to `checks`; if status is `BLOCKED`, add `"catalog_validation"` to `blocking_issues`

**Checkpoint**: `validate_catalog('dp-pet-001', 'RETEN-001')` returns a result with `status` in `{"OK", "WARN", "BLOCKED"}` with no exception. Gate 4 report for any case now includes `catalog_validation` in its `checks` array.

---

## Phase 5: User Story 3 — Standardized Manifests (Priority: P3)

**Goal**: All five pipeline tasks write `manifest.json` using the unified schema from `data-model.md` §2: `{case_id, task_id, schema_version, generated_at, gate_status: {gate3, gate4}, artifacts: [{role, path, size_bytes}]}`.

**Independent Test**: After running any pipeline task, verify its manifest parses and contains the required top-level keys: `python -c "import json; d=json.load(open('cases/dp-saas-001/outputs/aquis001/manifest.json')); assert all(k in d for k in ['case_id','task_id','schema_version','artifacts']); print('OK')"`.

### Implementation

- [x] T016 [P] [US3] Update `shared/pipeline/diag001_deliverables.py`: replace the `manifest_data` dict written to `outputs/diag001/manifest.json` with the standard schema — map existing named-file paths to `artifacts: [{role, path, size_bytes}]` using roles from `data_catalog.yaml`; add `task_id`, `schema_version`, `gate_status` keys; remove `pii_check_passed` and `gate1_status` top-level fields (gate data lives in `qa/gate1_report.json`)
- [x] T017 [P] [US3] Update `shared/pipeline/aquis001_deliverables.py`: replace `entries: [{path, size_bytes, ...}]` with `artifacts: [{role, path, size_bytes}]`; add `task_id`, `schema_version`, `gate_status`; remove `pii_clean`, `gate_pass`, `icp` fields from manifest root
- [x] T018 [P] [US3] Update `shared/pipeline/aquis002_deliverables.py`: replace `files: ["filename.xlsx", ...]` with `artifacts: [{role, path, size_bytes}]`; add `task_id`, `schema_version`, `gate_status`; remove `pii_check`, `pii_detections`, `page_count_e4`, `exception_flags` fields from manifest root
- [x] T019 [US3] Add manifest writing to `shared/pipeline/reten001.py`: at the end of `run()`, write `cases/{case_id}/outputs/reten001/manifest.json` using the standard schema; artifacts to declare: `churn_scores` (`outputs/churn_scores.csv`), `churn_history` (`outputs/churn_history.parquet`), `winback_segments` (`outputs/winback_segments.csv`); use `gate_status: {"gate3": ..., "gate4": "N/A"}` — read gate3 status from `qa/gate3_report.json` if it exists
- [x] T020 [US3] Add manifest writing to `shared/pipeline/expan001.py`: at the end of `run()`, write `cases/{case_id}/outputs/expan001/manifest.json`; artifacts: `segments_score` (`outputs/segments_score_file.csv`), `segmentation_dashboard` (`outputs/dashboard_segments.html`); gate_status from any existing gate3 report

**Checkpoint**: Manifest files for the 3 existing cases (dp-pet-001, dp-moda-001, dp-saas-001) all parse without error and have the `artifacts` key. For tasks not yet re-run, the old manifests remain — the validator uses `data_catalog.yaml` not the manifest for existence checks.

---

## Phase 6: Polish & Verification

**Purpose**: End-to-end smoke test across all cases.

- [x] T021 [P] Run `uv run pytest` from project root — must pass with zero new failures
- [x] T022 [P] Verify no direct I/O remains: `grep -rn "csv.DictReader\|pd\.read_csv\|open(" shared/generators/builders/content_maps/` — only `def` and comment lines, no live file reads
- [x] T023 Run catalog validation for all 3 cases and all tasks: write a one-off shell snippet or Python call that runs `validate_catalog(case_id, task_id)` for each (case_id, task_id) combination present in `cases/` and prints results — confirm no `BLOCKED` status for artifacts that should exist after the current pipeline state

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: Start immediately
- **Phase 2 (Foundational readers)**: Start after Phase 1 — T003–T007 are all parallelizable
- **Phase 3 (US1 migrations)**: All depend on Phase 2 completion — T008–T012 are all parallelizable with each other
- **Phase 4 (US2 catalog)**: T013 (YAML) can start any time; T014 depends on T013; T015 depends on T014
- **Phase 5 (US3 manifests)**: T016–T018 parallelizable; T019–T020 independent; Phase 5 is independent of Phases 3 and 4
- **Phase 6 (Polish)**: Depends on all prior phases

### User Story Dependencies

- **US1**: Depends on Phase 2 (reader functions) — cannot start before T003–T007 are done
- **US2**: T013 independent; T014 depends on T013; T015 depends on T014. US2 is independent of US1.
- **US3**: Fully independent of US1 and US2

### Parallel Opportunities

```bash
# Phase 2: all 5 readers in parallel
T003 read_viability_json    &
T004 read_lead_scores_raw   &
T005 read_churn_scores_raw  &
T006 read_segments_score    &
T007 read_channel_ranking   &
wait

# Phase 3: all 5 migrations in parallel (different files)
T008 diag001_map.py         &
T009 reten001_map.py        &
T010 aquis001_map.py        &
T011 aquis002_map.py        &
T012 expan001_map.py        &
wait

# Phase 5: all 3 updates in parallel, then 2 new manifests
T016 diag001_deliverables   &
T017 aquis001_deliverables  &
T018 aquis002_deliverables  &
wait
T019 reten001 manifest
T020 expan001 manifest
```

---

## Implementation Strategy

### MVP (US1 Only)

1. Phase 1: Setup (~5 min)
2. Phase 2: New readers — T003–T007 in parallel (~20 min)
3. Phase 3: Migrate all content maps — T008–T012 in parallel (~30 min)
4. **Validate**: grep check + pytest
5. **Deliverable**: DashboardGenerator and ReportGenerator both use unified reader layer

### Full Delivery

1. MVP (US1) complete
2. Phase 4: Data catalog + Gate 4 integration (US2) — T013 → T014 → T015 (~30 min)
3. Phase 5: Manifest standardization (US3) — T016–T020 (~45 min)
4. Phase 6: Polish + smoke test (~10 min)

---

## Notes

- [P] tasks write to different files — safe to run concurrently in a single session
- All reader functions follow the existing `None`/`[]` pattern — never raise on missing files
- US1 is the highest-ROI change: it fixes the root cause of the 4 observed failures
- US2 makes future drift detectable without manual debugging
- US3 provides per-run provenance — lower urgency but closes the traceability gap
- Renaming any pipeline output requires changes in exactly 1 reader + 1 catalog entry after this feature ships
