# Tasks: DIAG-001 PDF Deliverables Generator

**Input**: Design documents from `specs/005-diag001-pdf-deliverables/`

**Prerequisites**: plan.md ✅ | spec.md ✅ | research.md ✅ | data-model.md ✅ | contracts/pipeline_interface.md ✅

**Tests**: Unit and integration tests included for all builders and the orchestrator.

**Organization**: Tasks are grouped by user story (US1–US5 map to Entregáveis 1–5). Each US phase is independently implementable and testable.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: User story label (US1–US5) matching spec.md priorities
- Exact file paths included in all task descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Dependencies and directory scaffolding before any builder work begins.

- [x] T001 Add `openpyxl>=3.1` and `python-pptx>=1.0` to `requirements.txt`
- [x] T002 Create `shared/templates/diag001/` directory with empty placeholder files: `01_inventory.md.j2`, `02_scorecard.md.j2`, `03_viability.md.j2`, `04_roadmap.md.j2`, `05_handoff_brief.md.j2`
- [x] T003 [P] Create `tests/test_diag001_deliverables/` directory with `__init__.py`

**Checkpoint**: Dependencies updated, directories exist — builder work can begin.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared models, ICP configuration, and PII checker that every deliverable builder depends on. **No user story phase can begin until this phase is complete.**

**⚠️ CRITICAL**: T004, T005, and T006 must all complete before any US phase begins.

- [x] T004 Create `shared/generators/builders/diag001_models.py` with dataclasses: `EngagementConfig`, `DataSource`, `FieldInfo`, `QualityDimension`, `ViabilityEntry`, `DataGap`, `HandoffSession`, `PiiCheckReport`, `ScorecardResult`, `ViabilityResult`, `RoadmapResult`, `DeliverableManifest` — field definitions per `data-model.md`
- [x] T005 [P] Create `shared/generators/builders/diag001_vertical_config.py` with `VerticalConfig` dataclass and `get_config(vertical: str) -> VerticalConfig` factory covering all three verticals (`ecommerce-pet`, `ecommerce-moda`, `b2b-saas`) with healthy-data thresholds, risk signal definitions, task list (name + ID), and default viability rules per `research.md §4`
- [x] T006 [P] Create `shared/generators/builders/diag001_pii_checker.py` implementing `check_pii(data_dir: Path, dpa_confirmed: bool) -> PiiCheckReport` — scan column names and 10-row sample values for CPF (`\d{3}[.\-]?\d{3}[.\-]?\d{3}[.\-]?\d{2}`), email, phone, and name-column patterns; write result to `cases/{case_id}/qa/pii_check_report.json`
- [x] T007 [P] Write unit tests in `tests/test_diag001_deliverables/test_vertical_config.py`: all three verticals return valid `VerticalConfig`; unknown vertical raises `ValueError`; E-commerce config has guest checkout threshold; B2B SaaS config has MRR sync threshold
- [x] T008 [P] Write unit tests in `tests/test_diag001_deliverables/test_pii_checker.py`: CPF pattern detected; email pattern detected; clean CSV passes; DPA flag suppresses name-column blocking; `pii_check_report.json` written to correct path
- [x] T009 Create `shared/generators/builders/diag001_pdf_utils.py` with `compile_pdf(md_path: Path, pdf_path: Path) -> bool` wrapping the existing pandoc/xelatex pattern from `shared/pipeline/diag001.py:168`; returns `True` if compiled, `False` with `[WARN]` if pandoc absent

**Checkpoint**: Foundation complete — all US phases can start in parallel.

---

## Phase 3: User Story 1 — Data Inventory Report (Priority: P1) 🎯 MVP

**Goal**: Given a completed data source intake for any ICP, generate `01_inventory_report.pdf` (≤ 15 pages) containing source map, field fill rates, ICP-specific fields, and gap/overlap summary.

**Independent Test**: Run `cases/dp-pet-001/src/run_diag001_deliverables.py` with `--deliverable=1`; verify `outputs/diag001/01_inventory_report.pdf` exists, opens without error, and is ≤ 15 pages.

- [x] T010 [P] [US1] Write Jinja2 template `shared/templates/diag001/01_inventory.md.j2` with sections: YAML front matter, header (case_id, date, analyst, client_label, objective), source map table (name / system_type / format / rows / months / update_frequency), field availability table per source (field_name / data_type / fill_rate / is_critical), ICP-specific fields section (conditional on vertical), gap/overlap summary section
- [x] T011 [US1] Create `shared/generators/builders/diag001_inventory.py` implementing `build(case_id: str, config: VerticalConfig, engagement: EngagementConfig, sources: list[DataSource]) -> Path` — render `01_inventory.md.j2` via Jinja2, write `cases/{case_id}/outputs/diag001/01_inventory_report.md`, compile to `01_inventory_report.pdf` via `compile_pdf()`
- [x] T012 [P] [US1] Write unit tests in `tests/test_diag001_deliverables/test_inventory.py`: E-commerce variant includes guest_checkout_rate field; B2B SaaS variant includes CRM account/contact structure field; Markdown output contains all declared source names; missing source raises `ValueError`
- [x] T013 [US1] Write integration test in `tests/test_diag001_deliverables/test_inventory_integration.py`: call `diag001_inventory.build()` against dp-pet-001 raw fixture; assert `01_inventory_report.md` exists; assert `01_inventory_report.pdf` exists (or `[WARN]` logged if pandoc absent)

**Checkpoint**: Entregável 1 independently testable and deliverable.

---

## Phase 4: User Story 2 — Data Quality Scorecard (Priority: P1)

**Goal**: Generate `02_scorecard.pdf` and `02_scorecard.xlsx` with 5-dimension scores (Completude, Consistência, Temporalidade, Granularidade, Conformidade LGPD), written justifications per dimension, and a weighted composite score. Block generation if any justification is empty.

**Independent Test**: Run scorecard builder against dp-saas-001 QA fixtures; verify `02_scorecard.xlsx` has two tabs (`Scorecard`, `Resumo`); verify composite score equals weighted average of dimension scores to ±0.01.

- [x] T014 [P] [US2] Write Jinja2 template `shared/templates/diag001/02_scorecard.md.j2` with sections: header (engagement metadata), per-source scorecard table (dimension × score × weight × justification), composite score per source, engagement-level composite, overall status (ok/warning/blocked), dimension weight legend
- [x] T015 [US2] Create `shared/generators/builders/diag001_scorecard_pdf.py` implementing `build(case_id: str, config: VerticalConfig, engagement: EngagementConfig, quality_report: dict, gate1: dict, pii_report: PiiCheckReport) -> ScorecardResult` — derive 5 dimensions per source (extending `diag_scorecard.py:30`; add `lgpd_conformidade` score from `pii_report`); compute weighted composite; raise `ValueError` if any justification is empty; render template; write `02_scorecard.md` and compile `02_scorecard.pdf`; write `scorecard_full.json`
- [x] T016 [P] [US2] Create `shared/generators/builders/diag001_scorecard_xlsx.py` implementing `build(scorecard_result: ScorecardResult, output_path: Path) -> Path` — write `Scorecard` sheet (dimension rows with score/weight/justification) and `Resumo` sheet (per-source composite) using `pandas.ExcelWriter` with `openpyxl` engine
- [x] T017 [P] [US2] Write unit tests in `tests/test_diag001_deliverables/test_scorecard_composite.py`: composite formula correctness with custom weights summing to 1.0; LGPD score = 100 for clean data, 0 for PII + no DPA; empty justification raises `ValueError`; `scorecard_full.json` schema matches contract
- [x] T018 [US2] Write integration test in `tests/test_diag001_deliverables/test_scorecard_integration.py`: call both scorecard builders against dp-saas-001 fixtures; assert `02_scorecard.xlsx` exists with two sheets; assert all five dimension rows present in `Scorecard` sheet; assert composite in `Resumo` sheet within ±0.01 of manual calculation

**Checkpoint**: Entregável 2 independently testable and deliverable (PDF + XLSX).

---

## Phase 5: User Story 3 — Viability Assessment (Priority: P1)

**Goal**: Generate the viability matrix section covering ≥ 3 catalog tasks for the client's declared objective, with automatic ICP-specific rule application (guest checkout threshold, product usage absence). If all tasks are red, add Consultoria de Estruturação de Dados recommendation.

**Independent Test**: Run viability builder against dp-saas-001 fixture with `product_usage.csv` absent; verify RETEN-001 status is `yellow` or `red` in `viability.json`; verify matrix has ≥ 3 task rows.

- [x] T019 [P] [US3] Write Jinja2 template `shared/templates/diag001/03_viability.md.j2` with sections: section header "Entregável 3 — Avaliação de Viabilidade", viability matrix table (task_id / task_name / status emoji+label / unmet_preconditions / remediation_effort), all-red consultoria block (conditional), vertical-specific risk signal summary
- [x] T020 [US3] Create `shared/generators/builders/diag001_viability.py` implementing `build(case_id: str, config: VerticalConfig, engagement: EngagementConfig, quality_report: dict) -> ViabilityResult` — apply automatic ICP rules from `vertical_config`; enforce minimum 3 tasks (log `[WARN]` if fewer relevant); add consultoria entry when all tasks are red; render template; write `viability.json`; return `ViabilityResult`
- [x] T021 [P] [US3] Write unit tests in `tests/test_diag001_deliverables/test_viability_rules.py`: E-commerce guest_checkout_fill < 0.60 → RETEN-001 set to yellow; E-commerce channel_source_fill < 0.70 → AQUIS-002 set to red; B2B SaaS absent product_usage → RETEN-001 set to yellow; all-red case adds consultoria entry; ≥ 3 tasks always present for known verticals
- [x] T022 [US3] Write integration test in `tests/test_diag001_deliverables/test_viability_integration.py`: run viability builder for dp-saas-001 with MRR mismatch fixture; assert `viability.json` written correctly; assert consultoria absent when at least one task is green

**Checkpoint**: Entregável 3 independently testable as viability JSON + embedded Markdown section.

---

## Phase 6: User Story 4 — Gap Analysis & Remediation Roadmap (Priority: P2)

**Goal**: Generate `04_roadmap.pdf` (gap list + 90-day text timeline with correct dependency ordering) and `04_roadmap.pptx` (5 slides covering executive summary, gap list, remediation options, visual timeline, next task recommendation).

**Independent Test**: Run roadmap builder against dp-pet-001 viability fixture with ≥ 2 gaps; verify `04_roadmap.pptx` exists with exactly 5 slides; verify dependent gap is sequenced after its prerequisite in the `roadmap.json` timeline.

- [x] T023 [P] [US4] Write Jinja2 template `shared/templates/diag001/04_roadmap.md.j2` with sections: header, prioritized gap table (gap_id / priority_rank / root_cause / effort_estimate / upstream_deps / downstream_tasks), remediation options table (internal vs. external per gap), 90-day text timeline (formatted ASCII bar chart grouped by roadmap_day)
- [x] T024 [US4] Create `shared/generators/builders/diag001_roadmap.py` implementing `build_pdf(case_id: str, config: VerticalConfig, engagement: EngagementConfig, viability_result: ViabilityResult) -> RoadmapResult` — derive `DataGap` objects from `ViabilityEntry.unmet_preconditions`; run topological sort on `upstream_deps` to assign `roadmap_day`; render template; write `04_roadmap.md`, compile `04_roadmap.pdf`, write `roadmap.json`
- [x] T025 [US4] Add `build_pptx(roadmap_result: RoadmapResult, output_path: Path) -> Path` to `shared/generators/builders/diag001_roadmap.py` using `python-pptx`: slide 1 = executive summary (client_label, objective, composite_score, overall_viability); slide 2 = gap list table; slide 3 = remediation options table; slide 4 = 90-day timeline visual (bar shapes per gap); slide 5 = recommended next task; write `04_roadmap.pptx`
- [x] T026 [P] [US4] Write unit tests in `tests/test_diag001_deliverables/test_roadmap_pptx.py`: PPTX file has exactly 5 slides; slide title strings match spec; topological sort correctly sequences gap with upstream dependency after its prerequisite; gap with circular dependency raises `ValueError`

**Checkpoint**: Entregável 4 independently testable (PDF + PPTX with 5 slides).

---

## Phase 7: User Story 5 — Handoff Session Brief & Tracking (Priority: P2)

**Goal**: Generate `05_handoff_brief.pdf` with the 4-block 75-minute agenda; write `05_handoff_meta.json` when session is scheduled; update it with recording link post-session; flag overdue recording via `check_deadline()`.

**Independent Test**: Call `record_session()` with a `scheduled_datetime` 25 hours in the past and no recording link; assert `check_deadline()` returns `True`; assert `[WARN]` message surfaced by `quality-gate.py`.

- [x] T027 [P] [US5] Write Jinja2 template `shared/templates/diag001/05_handoff_brief.md.j2` with sections: header (case_id, scheduled_datetime, decisor_confirmed, client_label), 4-block agenda table (block / duration / content: Scorecard 20min / Viability 20min / Roadmap 20min / Q&A 15min), deliverable checklist (filenames of all 4 preceding PDFs), recording consent note, acceptance criteria reminder (5-day window)
- [x] T028 [US5] Create `shared/generators/builders/diag001_handoff.py` implementing four functions: `build_brief(case_id, config, engagement, manifest) -> Path` (render brief, compile PDF); `record_session(case_id, scheduled_datetime, decisor_confirmed) -> Path` (write `05_handoff_meta.json`); `record_recording(case_id, recording_link) -> None` (update JSON with link); `check_deadline(case_id) -> bool` (return True if `now() > recording_deadline and recording_link is None`)
- [x] T029 [P] [US5] Write unit tests in `tests/test_diag001_deliverables/test_handoff.py`: `check_deadline()` returns True when past deadline with no link; `check_deadline()` returns False when link is set; `check_deadline()` returns False when within deadline window; `record_recording()` idempotent on second call with same link; `05_handoff_meta.json` has correct `recording_deadline` = `scheduled_datetime + 24h`

**Checkpoint**: Entregável 5 independently testable (brief PDF + JSON tracking + deadline flag).

---

## Phase 8: Polish & Integration

**Purpose**: Wire all builders into the main orchestrator, generate per-case runners, extend QA gates, and validate end-to-end.

- [x] T030 Create `shared/pipeline/diag001_deliverables.py` implementing `run(case_id: str, vertical: str, engagement_config: dict | None = None) -> DeliverableManifest` — orchestrate: load config → Gate 1 → PII check → quality metrics (run `diag001.run()` if `quality_report.json` absent) → build Entregável 1 → build Entregável 2 (PDF + XLSX) → build Entregável 3 → build Entregável 4 (PDF + PPTX) → build Entregável 5 brief → assemble master PDF → write `manifest.json` → print summary table; implement `--case`, `--vertical`, `--dpa-confirmed` CLI args via `argparse` per `contracts/pipeline_interface.md`
- [x] T031 [P] Generate `cases/dp-saas-001/src/run_diag001_deliverables.py` — thin wrapper: `run(case_id="dp-saas-001", vertical="b2b-saas")`
- [x] T032 [P] Generate `cases/dp-pet-001/src/run_diag001_deliverables.py` — thin wrapper: `run(case_id="dp-pet-001", vertical="ecommerce-pet")`
- [x] T033 [P] Generate `cases/dp-moda-001/src/run_diag001_deliverables.py` — thin wrapper: `run(case_id="dp-moda-001", vertical="ecommerce-moda")`
- [x] T034 Extend `shared/validators/gate4.py` with `check_diag001_deliverables(case_id: str) -> dict` — verify all expected output files exist in `cases/{case_id}/outputs/diag001/`; verify `scorecard_full.json` schema (composite_score 0–100, all 5 dimensions present per source); verify `viability.json` has ≥ 3 tasks; verify `pii_check_report.json` has `passed: true`; return `{status: "OK"|"WARNING"|"BLOCKED", findings: list[str]}`
- [x] T035 Extend `scripts/quality-gate.py` to call `check_diag001_deliverables()` for each case and call `diag001_handoff.check_deadline()` for any case with `outputs/diag001/05_handoff_meta.json` present; print `[WARN] Recording deadline passed without recording link` if overdue
- [x] T036 Write end-to-end integration test in `tests/test_diag001_deliverables/test_pipeline_integration.py`: call `diag001_deliverables.run(case_id="dp-saas-001", vertical="b2b-saas")`; assert `DeliverableManifest` has no `None` paths except those requiring pandoc (skip PDF assertions if pandoc absent); assert `viability.json` present; assert `02_scorecard.xlsx` has two sheets; assert `04_roadmap.pptx` has 5 slides; assert `gate4.check_diag001_deliverables("dp-saas-001")` returns `status="OK"` or `"WARNING"`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately
- **Phase 2 (Foundation)**: Depends on Phase 1 — **BLOCKS all user story phases**
- **Phase 3 (US1)**: Requires Phase 2 complete
- **Phase 4 (US2)**: Requires Phase 2 complete; uses `pii_checker` output (T006)
- **Phase 5 (US3)**: Requires Phase 2 complete; uses `vertical_config` rules (T005)
- **Phase 6 (US4)**: Requires Phase 5 complete (consumes `ViabilityResult`)
- **Phase 7 (US5)**: Requires Phase 3–6 partial (brief references all deliverable filenames)
- **Phase 8 (Polish)**: Requires all US phases complete

### User Story Dependencies

- **US1 (P1)**: Independent after Phase 2
- **US2 (P1)**: Independent after Phase 2; uses `PiiCheckReport` from T006
- **US3 (P1)**: Independent after Phase 2; uses `VerticalConfig` from T005
- **US4 (P2)**: Depends on US3 (consumes `ViabilityResult`)
- **US5 (P2)**: Depends on US1–US4 (brief lists all deliverable paths in `DeliverableManifest`)

### Within Each Phase

- Templates ([P]) can be written while builder module is being coded
- Unit tests ([P]) can be written before or alongside the builder
- Integration tests run after both builder and template are complete

---

## Parallel Opportunities

### Phase 2 (Foundation)

```
T004 → sequential (other tasks depend on these models)
T005, T006 → parallel (independent modules)
T007, T008 → parallel (independent test files, can start after T005/T006)
T009 → parallel with T007/T008
```

### Phase 3 (US1)

```
T010, T012 → parallel (template + unit test — different files)
T011 → after T010 (template must exist before builder renders it)
T013 → after T011 (integration test requires builder)
```

### Phases 3–5 (after Phase 2 complete)

```
Phase 3 (US1) ─┐
Phase 4 (US2) ─┤ → all three can run in parallel
Phase 5 (US3) ─┘
```

---

## Implementation Strategy

### MVP (Entregável 1 only — US1)

1. Complete Phase 1 (Setup)
2. Complete Phase 2 (Foundation — T004 through T009)
3. Complete Phase 3 (US1 — T010 through T013)
4. **STOP and VALIDATE**: Confirm `01_inventory_report.pdf` generates correctly for dp-pet-001
5. Demo-ready: Entregável 1 is the least-dependent deliverable

### Incremental Delivery

1. Foundation + US1 → Entregável 1 ✅
2. Add US2 → Entregável 2 (PDF + XLSX) ✅
3. Add US3 → Entregável 3 (Viability) ✅ — at this point, three of five deliverables ready
4. Add US4 → Entregável 4 (Roadmap + PPTX) ✅
5. Add US5 → Entregável 5 (Handoff Brief) ✅
6. Polish → Orchestrator + Gate4 + runners ✅ — full pipeline complete

### Parallel Team Strategy

With two developers after Phase 2 completes:

- **Dev A**: US1 (Phase 3) + US4 (Phase 6 — sequential dependency on US3)
- **Dev B**: US2 (Phase 4) + US3 (Phase 5) + US5 (Phase 7)

---

## Notes

- [P] tasks = different files, no shared state, safe to parallelize
- [US*] label maps each task to a specific user story for traceability
- Each US phase is independently completable and testable before the next begins
- PDF compilation assertions in integration tests should be conditional on pandoc availability — use `shutil.which("pandoc")` to skip PDF assertions gracefully
- Commit after each phase checkpoint to preserve independent increments
- `diag001_models.py` (T004) is the single source of truth for all dataclass definitions — no duplicate class definitions across builder modules
- The existing `shared/generators/builders/diag_scorecard.py` is NOT replaced — `diag001_scorecard_pdf.py` extends its logic for the new 5-dimension formal deliverable
