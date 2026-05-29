# Tasks: Client Case Dashboard

**Input**: Design documents from `specs/003-client-case-dashboard/`

**Prerequisites**: plan.md ✅ | spec.md ✅ | research.md ✅ | data-model.md ✅ | contracts/ ✅

**Organization**: Tasks grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to ([US1]–[US5])

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Directory structure, dependencies, and design system foundation

- [x] T001 Create directory structure: `shared/templates/client-dashboard/components/`, `shared/templates/client-dashboard/styles/`, `shared/generators/builders/insights/`, `shared/generators/builders/charts/`, `shared/generators/readers/`, `tests/generators/`
- [x] T002 [P] Add `jinja2` to requirements.txt (if not already present; plotly and pandas are already in the approved stack)
- [x] T003 [P] Create `shared/templates/client-dashboard/styles/main.css` with all design tokens and base layout rules per research.md Decision 4 (CSS variables, 8-point grid, card components, status badge variants, tab navigation base, typography scale)
- [x] T004 [P] Create `shared/generators/__init__.py` and `shared/generators/builders/__init__.py` as empty module markers

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core data types, readers, and generator skeleton that every user story depends on

**⚠️ CRITICAL**: No user story implementation can begin until this phase is complete

- [x] T005 Define all TypedDicts from data-model.md in `shared/generators/models.py`: `DashboardContext`, `CaseSummary`, `TaskSection`, `InsightMetric`, `Deliverable`, `ImportGuide`, `ModelCardSummary`, `EmbeddedChart`, `TimelineEvent` — with `Literal` types for status fields
- [x] T006 [P] Define error types in `shared/generators/errors.py`: `InputValidationError`, `GateDependencyError`, `OutputValidationError` — each with a message attribute and the failing file/check name
- [x] T007 [P] Implement `cases.yaml` reader in `shared/generators/readers/cases_reader.py`: reads `tracker/cases.yaml`, returns case metadata dict keyed by `case_id`, exposes `get_case(case_id)` and `get_contracted_tasks(case_id)`
- [x] T008 [P] Implement QA report readers in `shared/generators/readers/qa_readers.py`: `read_gate1_report(case_id)`, `read_gate3_report(case_id)`, `read_gate4_report(case_id)`, `read_metrics_json(case_id)`, `read_scorecard_json(case_id)` — each returns parsed dict or `None` if file absent
- [x] T009 Create `DashboardGenerator` class in `shared/generators/dashboard_generator.py` with method stubs: `__init__(case_id)`, `validate_inputs()`, `check_gate_status()`, `build_context() → DashboardContext`, `render(ctx) → str`, `write(html)`
- [x] T010 Set up Jinja2 template environment in `shared/generators/template_engine.py`: `FileSystemLoader` pointing to `shared/templates/client-dashboard/`, `Environment` with `autoescape=True`, helper function `get_template(name)`
- [x] T011 Create `DashboardValidator` skeleton in `shared/generators/validator.py` with `validate(html: str, case_id: str) → list[str]` returning a list of violation strings (empty = pass)

**Checkpoint**: Foundation ready — all user story phases can now begin

---

## Phase 3: User Story 1 — View Case Deliverables (Priority: P1) 🎯 MVP

**Goal**: A client can open their dashboard and see all contracted tasks with status badges (Ready / In Progress / Pending / Blocked) and a list of deliverables for each completed task — downloadable or viewable in one click.

**Independent Test**: Open the generated `dashboard_client.html` in a browser. With DIAG-001 marked as `ready`, its section shows a green "Ready" badge and lists "Data Readiness Report" and "Data Scorecard" as accessible deliverables. RETEN-001 shows a muted "Pending" badge with no download buttons. No broken links appear.

- [x] T012 [P] [US1] Create `shared/templates/client-dashboard/components/header.html.j2`: case ID, vertical, status label, project start date, primary contact line — uses `CaseSummary` context
- [x] T013 [P] [US1] Create `shared/templates/client-dashboard/components/task-diag.html.j2`: DIAG-001 section with status badge, data sources assessed count, readiness verdict badge, and deliverable list (Data Readiness Report + Data Scorecard) — insight and chart slots are empty `{% block %}` placeholders for Phase 4
- [x] T014 [P] [US1] Create `shared/templates/client-dashboard/components/task-reten.html.j2`: RETEN-001 section with status badge and deliverable list (Churn Score File, Churn Dashboard, Win-Back Playbook, Model Card) — insight and download slots are empty placeholders for Phases 4 and 6
- [x] T015 [P] [US1] Create `shared/templates/client-dashboard/components/task-aquis002.html.j2`: AQUIS-002 section with status badge and deliverable list (Cohort Dashboard, Channel Ranking, Budget Reallocation Memo)
- [x] T016 [P] [US1] Create `shared/templates/client-dashboard/components/task-aquis001.html.j2`: AQUIS-001 section with status badge and deliverable list (Lead Score File, SDR Prioritization View, Scoring Report)
- [x] T017 [P] [US1] Create `shared/templates/client-dashboard/components/task-expan001.html.j2`: EXPAN-001 section with status badge and deliverable list (Segmentation Score File, Segmentation Dashboard, LTV Report)
- [x] T018 [US1] Create root `shared/templates/client-dashboard/dashboard.html.j2`: full HTML shell that inlines `main.css`, includes `header.html.j2`, then conditionally includes each task component only if its `task_id` is in `contracted_tasks` (per research.md Decision 6), followed by placeholder `{% include 'components/timeline.html.j2' %}` (creates empty file for now)
- [x] T019 [US1] Implement `CaseSummaryBuilder` in `shared/generators/builders/case_builder.py`: reads `cases.yaml` via T007, maps `vertical` → human-readable label (e.g., `ecommerce-pet` → "E-commerce Pet"), sets `primary_contact` to "Cairo Cananéa, Conectivo"
- [x] T020 [US1] Implement `TaskSectionBuilder` in `shared/generators/builders/task_builder.py`: reads task statuses from `cases.yaml`, maps pipeline status (YAML task status) to dashboard status (`ready`/`in_progress`/`pending`/`blocked`), builds `TaskSection` list — insights and charts left as empty lists (populated in Phase 4)
- [x] T021 [US1] Implement `DeliverableBuilder` in `shared/generators/builders/deliverable_builder.py`: for each task, checks `gate4_report.json` and file existence in `cases/{case_id}/outputs/` to set `Deliverable.status`; sets `download_type="none"` and `download_payload=None` for now (score file encoding handled in Phase 6)
- [x] T022 [US1] Wire `build_context()` in `DashboardGenerator` (`shared/generators/dashboard_generator.py`) to call `CaseSummaryBuilder`, `TaskSectionBuilder`, and `DeliverableBuilder` and assemble `DashboardContext`
- [x] T023 [US1] Implement `render()` and `write()` in `DashboardGenerator`: `render()` calls `get_template('dashboard.html.j2').render(ctx)`, `write()` writes to `cases/{case_id}/outputs/dashboard_client.html` and prints the output path
- [x] T024 [US1] Implement first 3 `DashboardValidator` checks in `shared/generators/validator.py`: (1) required `<section id="diag-001">` always present, (2) sections for non-contracted tasks absent, (3) no external resource references (`http://`, `https://`, `//cdn`)
- [x] T025 [US1] Smoke test (manual): run `python shared/generators/dashboard_generator.py --case-id dp-pet-001` against synthetic data with only DIAG-001 ready; open HTML in browser; confirm header shows correct case info, DIAG-001 section shows "Ready" badge with deliverable list, RETEN-001 and AQUIS-002 show muted "Pending" state

**Checkpoint**: US1 fully functional — a static deliverable-status dashboard is openable in-browser with correct per-case content

---

## Phase 4: User Story 2 — Read Key Insights at a Glance (Priority: P1)

**Goal**: A non-technical client can identify the most critical finding from each completed task in under 60 seconds without opening any file — all key metrics and charts are surfaced inline in the task sections.

**Independent Test**: Generate dashboard with all three dp-pet-001 tasks ready. Open in browser. Without clicking any link: find the number of customers at critical churn risk, the top acquisition channel by LTV, and the data readiness verdict — in under 60 seconds. Two Plotly charts appear in the RETEN-001 section.

- [x] T026 [P] [US2] Implement DIAG-001 `InsightMetricBuilder` in `shared/generators/builders/insights/diag_insights.py`: reads `scorecard.json` + `gate1_report.json`, returns 3 `InsightMetric` objects: sources assessed count, readiness verdict (emphasis based on verdict type), data risk count
- [x] T027 [P] [US2] Implement RETEN-001 `InsightMetricBuilder` in `shared/generators/builders/insights/reten_insights.py`: reads `churn_scores.csv`, returns 4 metrics: total customers scored, count per risk segment (high+critical flagged as `danger`/`warning`), score date, valid-until date
- [x] T028 [P] [US2] Implement AQUIS-002 `InsightMetricBuilder` in `shared/generators/builders/insights/aquis002_insights.py`: reads `channel_ranking.csv`, returns 3 metrics: top channel by LTV name, that channel's D365 LTV value, and a budget reallocation one-liner from the highest/lowest LTV channels
- [x] T029 [P] [US2] Implement AQUIS-001 `InsightMetricBuilder` in `shared/generators/builders/insights/aquis001_insights.py`: reads `lead_scores.csv`, returns 4 metrics: count per priority tier (hot/warm/nurture/suppress); hot tier highlighted with `positive` emphasis
- [x] T030 [P] [US2] Implement EXPAN-001 `InsightMetricBuilder` in `shared/generators/builders/insights/expan001_insights.py`: reads `segments_score_file.csv`, returns 3 metrics: customer count per value tier, projected LTV uplift for high-value segment, high-value segment as % of active base
- [x] T031 [P] [US2] Implement RETEN-001 `EmbeddedChartBuilder` in `shared/generators/builders/charts/reten_charts.py`: builds risk segment donut chart and score distribution histogram using Plotly; uses design tokens for colors; returns 2 `EmbeddedChart` objects with `to_html(full_html=False, include_plotlyjs=False)` (Plotly JS injected once at root template level)
- [x] T032 [P] [US2] Implement AQUIS-002 `EmbeddedChartBuilder` in `shared/generators/builders/charts/aquis002_charts.py`: builds LTV by channel grouped bar (D30/D90/D180/D365) and payback by channel horizontal bar; returns 2 `EmbeddedChart` objects
- [x] T033 [P] [US2] Implement EXPAN-001 `EmbeddedChartBuilder` in `shared/generators/builders/charts/expan001_charts.py`: builds segment size + revenue stacked bar and LTV 12m vs. 24m by segment grouped bar; returns 2 `EmbeddedChart` objects
- [x] T034 [P] [US2] Implement AQUIS-001 `EmbeddedChartBuilder` in `shared/generators/builders/charts/aquis001_charts.py`: builds priority tier donut chart; returns 1 `EmbeddedChart`
- [x] T035 [P] [US2] Implement DIAG-001 `EmbeddedChartBuilder` in `shared/generators/builders/charts/diag_charts.py`: builds data quality score horizontal bar (one bar per data source, colored by quality level); returns 1 `EmbeddedChart`
- [x] T036 [US2] Update all 5 task component templates to render insight metric card grid and embedded chart divs: `task-diag.html.j2`, `task-reten.html.j2`, `task-aquis001.html.j2`, `task-aquis002.html.j2`, `task-expan001.html.j2` in `shared/templates/client-dashboard/components/`
- [x] T037 [US2] Update `TaskSectionBuilder` in `shared/generators/builders/task_builder.py` to dispatch insight and chart builders per task type (using task_id as the dispatch key) when task status is `ready`
- [x] T038 [US2] Update `dashboard.html.j2` to include Plotly JS bundle exactly once (`include_plotlyjs='cdn'` replaced with inline bundle via `plotly.offline.get_plotlyjs()`) at `<head>` level

**Checkpoint**: US1 + US2 complete — dashboard shows inline metrics and charts for all ready tasks

---

## Phase 5: User Story 3 — Navigate Between Tasks (Priority: P2)

**Goal**: A client can navigate between task sections via tabs without a page reload; active section is clearly highlighted; completed tasks have a visual checkmark in the nav.

**Independent Test**: Open dp-pet-001 dashboard with all 3 tasks ready. Click "AQUIS-002" tab — its section becomes visible; header and DIAG-001 section scroll out of view. A green checkmark appears next to all three task names in the nav. At 768px viewport width, the tabs remain usable.

- [x] T039 [US3] Create `shared/templates/client-dashboard/components/nav.html.j2`: horizontal tab row, one tab per contracted task; each tab shows task label + status icon (✓ for ready, spinner for in_progress, nothing for pending, ⚠ for blocked); tab `data-target` attribute used by JS
- [x] T040 [US3] Add inline vanilla JavaScript (no external library) to `shared/templates/client-dashboard/dashboard.html.j2`: tab click hides all task sections, shows the targeted section, updates active class on tab; also handles direct URL hash navigation (`#reten-001`)
- [x] T041 [US3] Add Plotly JS bundle size check to `DashboardValidator` in `shared/generators/validator.py`: confirm bundle is present exactly once in rendered HTML (count occurrences of `Plotly.newPlot`)
- [x] T042 [US3] Smoke test (manual): open dashboard at 1280px and 768px viewport widths; verify tab switching works, active tab is visually distinct, and status icons correctly reflect task statuses

**Checkpoint**: US1 + US2 + US3 complete — navigable multi-section dashboard with insight metrics

---

## Phase 6: User Story 4 — Access Score File and Report (Priority: P2)

**Goal**: A client can download the score file as a correctly named CSV from the dashboard itself, and access a collapsible 3-step import guide and model card summary — all without any email exchange or server.

**Independent Test**: From the dp-pet-001 dashboard, click the "Baixar Score File" button. A CSV file named `churn_scores_dp-pet-001_<score_date>.csv` downloads. Open it and confirm `customer_id`, `churn_score`, `risk_segment`, `recommended_action`, `churn_type`, `model_version`, `score_date`, `valid_until` columns are all present. Click "Como importar no Klaviyo" — 3 steps expand.

- [x] T043 [P] [US4] Implement score file base64 encoder in `shared/generators/builders/score_file_encoder.py`: reads score CSV path, returns base64 `data:text/csv;base64,...` URI string and suggested filename formatted as `{score_type}_{case_id}_{score_date}.csv`
- [x] T044 [P] [US4] Implement `ImportGuideBuilder` in `shared/generators/builders/import_guide_builder.py`: returns `ImportGuide` with 3-step instructions for Klaviyo (Pet/Moda), HubSpot (SaaS lead scores), or Salesforce (SaaS churn scores) — keyed by `(case_id, task_id)`
- [x] T045 [US4] Implement `ModelCardSummaryBuilder` in `shared/generators/builders/model_card_builder.py`: parses `cases/{case_id}/qa/model_card.md` for algorithm name and top 3 features (plain language); reads `gate3_report.json` for AUC-ROC and derives `performance_tier` label (e.g., "Forte (AUC 0.76)"); reads score date and valid-until from `churn_scores.csv`
- [x] T046 [US4] Update `task-reten.html.j2` with: score file download `<a>` tag (base64 data-URI), JS-triggered click on button press, collapsible `<details>` import guide section, collapsible model card summary section in `shared/templates/client-dashboard/components/task-reten.html.j2`
- [x] T047 [US4] Update `task-aquis001.html.j2` with lead score file download button and HubSpot/Salesforce import guide collapsible in `shared/templates/client-dashboard/components/task-aquis001.html.j2`
- [x] T048 [US4] Update `task-expan001.html.j2` with segmentation score file download button and Klaviyo import guide collapsible in `shared/templates/client-dashboard/components/task-expan001.html.j2`
- [x] T049 [US4] Wire `ModelCardSummaryBuilder`, `ImportGuideBuilder`, and `ScoreFileEncoder` into `DeliverableBuilder` in `shared/generators/builders/deliverable_builder.py`: populate `download_type`, `download_payload`, `filename`, `import_guide`, `model_card_summary` fields on score file `Deliverable` objects
- [x] T050 [US4] Add score file download validation to `DashboardValidator` in `shared/generators/validator.py`: check that data-URI `<a>` tags in rendered HTML start with `data:text/csv;base64,` and are non-empty; add total file size assertion (< 5MB)
- [x] T051 [US4] Smoke test (manual): download churn score CSV from dp-pet-001 dashboard; open in Excel/Numbers/LibreOffice; verify all 8 required fields present including `churn_type`; expand "Como importar no Klaviyo" collapsible and verify 3 steps shown

**Checkpoint**: US1 + US2 + US3 + US4 complete — full operational dashboard, clients can act on outputs without any email

---

## Phase 7: User Story 5 — Understand Case Timeline (Priority: P3)

**Goal**: A client can view a visual project timeline showing planned and actual delivery dates for each phase, with overdue items flagged and unexpired using plain language.

**Independent Test**: Open dp-pet-001 dashboard; scroll to timeline section. See 5 milestones: Project Start, DIAG-001 Delivery, Main Tasks Delivery, Handoff Session, Feedback Session. Completed milestones are filled; upcoming are outlined. Set one milestone to overdue in fixture data — its indicator turns amber and a note appears (no technical jargon).

- [x] T052 [US5] Implement `TimelineEventBuilder` in `shared/generators/builders/timeline_builder.py`: reads `tracker/cases.yaml` for task `started_at`, `deadline`, `delivered_at` dates; computes status (`completed`, `in_progress`, `upcoming`, `overdue`) relative to current date; generates plain-language `note` for overdue items (e.g., "Aguardando dados da sua equipe")
- [x] T053 [US5] Create `shared/templates/client-dashboard/components/timeline.html.j2`: horizontal step-progress layout; each milestone is a circle + label + date; completed = filled accent color; in_progress = pulsing outline; overdue = warning amber with note tooltip; upcoming = grey outline
- [x] T054 [US5] Integrate timeline section into `shared/templates/client-dashboard/dashboard.html.j2` below all task sections; `TimelineEventBuilder` wired into `build_context()` in `shared/generators/dashboard_generator.py`
- [x] T055 [US5] Smoke test (manual): modify synthetic fixture to set one task deadline to yesterday; generate dashboard; confirm overdue milestone renders with amber color and note; confirm overall layout still fits without overflow at 1280px

**Checkpoint**: All 5 user stories complete — full client dashboard deliverable

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Case wrapper scripts, test suite, end-to-end validation, and CLI hardening

- [x] T056 [P] Create `cases/dp-pet-001/src/generate_client_dashboard.py`: thin wrapper calling `DashboardGenerator(case_id='dp-pet-001').validate_inputs(); ... .write(html)`
- [x] T057 [P] Create `cases/dp-moda-001/src/generate_client_dashboard.py`: thin wrapper for dp-moda-001 (tasks: DIAG-001 + RETEN-001 + EXPAN-001)
- [x] T058 [P] Create `cases/dp-saas-001/src/generate_client_dashboard.py`: thin wrapper for dp-saas-001 (tasks: DIAG-001 + AQUIS-001 + RETEN-001)
- [x] T059 [P] Implement full CLI with `argparse` in `shared/generators/dashboard_generator.py`: `--case-id` (required), `--output-dir` (optional), `--dry-run` flag; proper exit codes (0/1/2/3) per contract; `if __name__ == "__main__"` block
- [x] T060 Write pytest test suite in `tests/generators/test_dashboard_generator.py`: (a) `validate_inputs()` raises `InputValidationError` when `gate4_report.json` missing; (b) `check_gate_status()` raises `GateDependencyError` when gate4 status is `FAILED`; (c) `build_context()` returns correct `contracted_tasks` list for dp-pet-001; (d) rendered HTML passes all `DashboardValidator` checks using synthetic fixture data (seed=42 / demo mode)
- [x] T061 [P] Verify `DashboardValidator` file size assertion in `shared/generators/validator.py`: add test in `test_dashboard_generator.py` that generates all 3 case dashboards and asserts `len(html.encode()) < 5_242_880` (5MB)
- [x] T062 Run `python shared/generators/dashboard_generator.py --case-id dp-pet-001` (+ moda + saas) against synthetic demo-mode data; confirm all 3 `dashboard_client.html` files generated; open each in browser; confirm `DashboardValidator.validate()` returns no violations for any
- [x] T063 [P] Update `specs/003-client-case-dashboard/quickstart.md` with any corrections (dependency versions, exact file paths, troubleshooting notes) discovered during implementation

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately; T002, T003, T004 parallel
- **Foundational (Phase 2)**: Depends on Phase 1 completion; T006, T007, T008 parallel once T005 done
- **US1 (Phase 3)**: Depends on Phase 2; T012–T017 parallel, then T018 → T019–T021 parallel, then T022 → T023 → T024 → T025
- **US2 (Phase 4)**: Depends on Phase 3; T026–T035 all parallel, then T036 → T037 → T038
- **US3 (Phase 5)**: Depends on Phase 3 (US1); T039 → T040 → T041 → T042
- **US4 (Phase 6)**: Depends on Phase 3 (US1); T043–T044 parallel, T045, T046–T048 parallel, T049 → T050 → T051
- **US5 (Phase 7)**: Depends on Phase 3 (US1); T052 → T053 → T054 → T055
- **Polish (Phase 8)**: Depends on all user story phases; T056–T059 parallel, T060 → T061 → T062 → T063

### User Story Dependencies

- **US1 (P1)**: Can start after Foundational — blocks nothing in US2–US5
- **US2 (P1)**: Can start after US1 (needs rendered template structure)
- **US3 (P2)**: Can start after US1 independently of US2
- **US4 (P2)**: Can start after US1 independently of US2 and US3
- **US5 (P3)**: Can start after US1 independently of US2, US3, US4

---

## Parallel Example: User Story 2 (Insights Phase)

```bash
# All insight builders can be developed in parallel (different files):
Task: "DIAG-001 InsightMetricBuilder in builders/insights/diag_insights.py"    # T026
Task: "RETEN-001 InsightMetricBuilder in builders/insights/reten_insights.py"  # T027
Task: "AQUIS-002 InsightMetricBuilder in builders/insights/aquis002_insights.py" # T028
Task: "AQUIS-001 InsightMetricBuilder in builders/insights/aquis001_insights.py" # T029
Task: "EXPAN-001 InsightMetricBuilder in builders/insights/expan001_insights.py" # T030

# All chart builders can be developed in parallel:
Task: "RETEN-001 charts in builders/charts/reten_charts.py"    # T031
Task: "AQUIS-002 charts in builders/charts/aquis002_charts.py" # T032
Task: "EXPAN-001 charts in builders/charts/expan001_charts.py" # T033
Task: "AQUIS-001 chart in builders/charts/aquis001_charts.py"  # T034
Task: "DIAG-001 chart in builders/charts/diag_charts.py"       # T035
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001–T004)
2. Complete Phase 2: Foundational — CRITICAL (T005–T011)
3. Complete Phase 3: US1 — View Case Deliverables (T012–T025)
4. **STOP and VALIDATE**: Run smoke test T025; open dashboard in browser; verify status badges and deliverable lists render correctly for dp-pet-001
5. Deliver MVP: client can open dashboard and see what's ready — no inline charts yet

**MVP task count**: 25 tasks (Phases 1–3)

### Incremental Delivery

1. MVP (Phases 1–3): Deliverable status dashboard → sharable immediately after DIAG-001 delivery
2. Add US2 (Phase 4): Inline insights + charts → full analytical dashboard
3. Add US3 (Phase 5): Tab navigation → polished multi-section UX
4. Add US4 (Phase 6): Score file download + guides → zero-friction file delivery
5. Add US5 (Phase 7): Timeline → trust and transparency layer
6. Polish (Phase 8): Tests, CLI, all 3 cases validated end-to-end

### Parallel Opportunities Summary

| Phase | Parallel tasks |
|-------|---------------|
| Phase 1 | T002, T003, T004 |
| Phase 2 | T006, T007, T008 (after T005) |
| Phase 3 | T012–T017 (6 templates simultaneously) |
| Phase 4 | T026–T035 (10 builders simultaneously) |
| Phase 6 | T043, T044 (then T046–T048) |
| Phase 8 | T056–T059, T063 |

---

## Notes

- [P] tasks write to different files — no merge conflicts when run concurrently
- [Story] labels map directly to spec.md user stories for traceability
- Tests are not included per story (not requested in spec); pytest suite is in Phase 8
- Plotly JS bundle is injected once at root template level — chart builders MUST use `include_plotlyjs=False`
- Score file base64 encoding happens at `build_context()` time, not at template render time — keep CSV reading out of Jinja2 templates
- `DashboardValidator` is the final gate before `write()` — any violation raises `OutputValidationError` and no file is written
- Commit after each phase checkpoint; use the case wrapper scripts (T056–T058) as the handoff interface
