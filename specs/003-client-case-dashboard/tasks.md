# Tasks: Client Case Analytics Dashboard

**Input**: Design documents from `specs/003-client-case-dashboard/`

**Prerequisites**: plan.md ✅ | spec.md ✅ | research.md ✅ | data-model.md ✅ | contracts/ ✅

**Spec version**: Updated 2026-05-29 based on `project/dashboard-spec.md`

**Organization**: Tasks grouped by user story (6 stories from updated spec.md) to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to ([US1]–[US6])

---

## Baseline: Previously Completed (Old Spec — v1)

The following work was completed against the initial spec (simpler static dashboard with Plotly, light theme, no trend charts, no filters):

- ✅ T001–T011: Project structure, Jinja2 env, basic TypedDicts (pre-new-entities), error types, QA readers, generator/validator skeletons
- ✅ T012–T025: Basic task section templates (status badges, static deliverable lists), CaseSummaryBuilder, TaskSectionBuilder, DeliverableBuilder, basic render/write pipeline, basic validator checks
- ✅ T026–T038: InsightMetricBuilders (all 5 tasks), Plotly chart builders, template insight/chart wiring
- ✅ T039–T042: Tab navigation + client-side tab switching JS
- ✅ T043–T051: Score file base64 encoding, ImportGuideBuilder, ModelCardSummaryBuilder, score file download + collapsibles
- ✅ T052–T055: TimelineEventBuilder, timeline template, timeline integration
- ✅ T056–T063: Case wrapper scripts, CLI argparse, pytest suite (gate validation + structure checks), end-to-end smoke tests

**Carryforward gap**: The above implementation uses Plotly (~3MB), light theme, system fonts, no 12-week trends, no interactive score table, no win-back pipeline, no sidebar nav, no freshness indicator, no filters. Phases below bring the dashboard to the updated spec.

---

## Phase 1: Design System & Asset Migration

**Purpose**: Replace Plotly with Chart.js, install dark theme, embed Fraunces + DM Sans fonts. Unblocks all subsequent visual work.

- [X] T064 Download and vendor Chart.js v4 minified bundle to `shared/assets/client-dashboard/chartjs.min.js`; verify file is under 250KB and opens without network access
- [X] T065 [P] Obtain Fraunces variable woff2 font file (open license) and DM Sans variable woff2; place both in `shared/assets/client-dashboard/fonts/`; write helper `shared/generators/asset_inliner.py` with `inline_file_as_base64(path) → str` and `inline_js(path) → str`
- [X] T066 Rewrite `shared/assets/client-dashboard/styles/dashboard.css` with the dark-theme design system per plan.md Technical Context: `--bg`, `--surface`, `--surface2`, `--border`, `--border-em`, `--ink`, `--muted`, `--subtle`, semantic colors, risk tier colors, 4px spacing scale, 8px border-radius cards, Fraunces for display + DM Sans for interface; remove all old light-theme tokens
- [X] T067 Update `shared/generators/template_engine.py` to pass `chartjs_bundle` (inlined JS string), `css` (inlined stylesheet), and `font_face_css` (base64 @font-face declarations) as global Jinja2 globals via `env.globals` — so all templates can reference `{{ chartjs_bundle | safe }}` and `{{ css | safe }}`
- [X] T068 Update root template `shared/templates/client-dashboard/dashboard.html.j2` to embed Chart.js bundle in `<head>` via `{{ chartjs_bundle | safe }}`, embed CSS, embed font-face block; remove Plotly `<script>` include

---

## Phase 2: Foundational Data Layer Update

**Purpose**: Add new TypedDicts and data readers required by updated spec. Blocks Phase 3 (score table) and Phase 6 (freshness).

**⚠️ CRITICAL**: Phases 3–8 depend on these readers and models being available.

- [X] T069 Extend `shared/generators/models.py` with new TypedDicts from data-model.md: `DataFreshnessMetadata`, `DataSource`, `TrendPoint`, `WinBackSegment`, `ScoreRecord`, `CohortChannel`, `RFMSegment`; update `DashboardContext` to add `freshness: DataFreshnessMetadata`; update `TaskSection` to add `score_records`, `churn_trend`, `winback_segments`, `cohort_channels`, `rfm_segments` optional fields
- [X] T070 [P] Implement `shared/generators/readers/parquet_reader.py`: `read_churn_history(case_id) → list[TrendPoint]` (reads `churn_history.parquet`, maps week_label, pct_at_risk, mrr_at_risk columns); `read_cohort_by_channel(case_id) → list[CohortChannel]` (reads `cohort_by_channel.parquet`, maps all LTV + retention curve columns); raises `InputValidationError` if file missing and task is `ready`
- [X] T071 [P] Implement `shared/generators/readers/meta_reader.py`: `read_dashboard_meta(case_id) → DataFreshnessMetadata` (reads `cases/{case_id}/outputs/dashboard_meta.json`, maps all fields including `data_freshness` dict to `list[DataSource]`); raises `InputValidationError` if file absent
- [X] T072 [P] Implement `shared/generators/readers/winback_reader.py`: `read_winback_segments(case_id) → list[WinBackSegment]` (reads `winback_segments.csv`, maps segment_name, criterion, customer_count, ltv_avg, estimated_recoverable_revenue, top_cancellation_reason, pct_with_active_email, action columns; `download_payload` encoded inline as base64)
- [X] T073 Update `shared/generators/readers/qa_readers.py` to add `read_score_records(case_id) → list[ScoreRecord]` (reads `churn_scores.csv`, maps all ScoreRecord fields; for SaaS: maps account_name, mrr, days_to_renewal, cs_owner from CSV columns)
- [X] T074 Update `shared/generators/builders/chart_builder_base.py` (create new file): define `ChartConfig` = `dict` and `build_chartjs_line_config(labels, datasets, options) → dict`, `build_chartjs_bar_config(...)`, `build_chartjs_doughnut_config(...)` helpers that return Chart.js-compatible JSON config objects using the dark-theme palette constants

**Checkpoint**: New data layer ready — all Phase 3+ builders can be written

---

## Phase 3: User Story 1 — Churn Action Flow (Priority: P1) 🎯 MVP

**Goal**: A marketing manager exports a filtered ESP-ready churn list in under 5 minutes. Score table renders with tier filter, sort, pagination, and multi-select CSV export. Win-back pipeline shows 5 segments. Score file download works via base64 URI.

**Independent Test**: Generate dp-pet-001 dashboard with RETEN-001 ready. Open in browser. Apply "Critical only" filter → table shows only critical customers. Select all → export CSV → file contains `customer_id`, `churn_score`, `risk_segment`, `churn_type`, `ticket_avg`, `days_at_risk`, `top_signal`, `recommended_action`. Win-back section shows 5 segment cards with counts and estimated revenue.

- [X] T075 [P] [US1] Rewrite `shared/generators/builders/charts/reten_charts.py`: replace Plotly with Chart.js configs using `build_chartjs_bar_config` (risk distribution horizontal bar, dark palette, risk tier colors) and `build_chartjs_doughnut_config` (MRR by tier for SaaS); return 2 `EmbeddedChart` objects with `config` dict (not `html_div`)
- [X] T076 [P] [US1] Implement `shared/generators/builders/winback_builder.py`: calls `read_winback_segments(case_id)`, populates `WinBackSegment.download_payload` via `ScoreFileEncoder` per segment; returns `list[WinBackSegment]`
- [X] T077 [P] [US1] Update `shared/generators/readers/qa_readers.py` to call `read_score_records(case_id)` and attach result to `TaskSection.score_records` in `TaskSectionBuilder` (only when task is `ready`)
- [X] T078 [US1] Rewrite `shared/templates/client-dashboard/modules/mod-reten-ecomm.html.j2` (new path per plan.md structure): render risk distribution Chart.js bar, then score table with client-side filter chips (tier, churn_type), sort headers (▴/▾), pagination (20/page), multi-row checkboxes, bulk-count badge (`N clientes · R$ X MRR`), and "Exportar selecionados" button that builds and downloads a filtered CSV from embedded JSON data
- [X] T079 [US1] Add win-back pipeline section to `mod-reten-ecomm.html.j2`: 5 segment cards below the score table; each card: segment name, criterion, customer_count, ltv_avg (if present), estimated_recoverable_revenue, action button; "Exportar segmento" button uses segment's `download_payload` base64 URI
- [X] T080 [US1] Create `shared/templates/client-dashboard/modules/mod-reten-saas.html.j2`: MRR donut Chart.js doughnut, account list table with days_to_renewal × churn_score sort, CS owner filter dropdown, renewal window filter chips (≤30d / 31–60d / 61–90d)
- [X] T081 [US1] Update `shared/generators/builders/task_builder.py` to dispatch `WinBackBuilder` and attach `score_records`, `winback_segments` to `TaskSection`; use `vertical` from `CaseSummary` to choose ecomm vs. SaaS RETEN template
- [X] T082 [US1] Add inline JavaScript for score table behavior to `mod-reten-ecomm.html.j2` (self-contained, no external lib): filter chips toggle active class + refilter displayed rows; sort click cycles asc/desc; pagination prev/next buttons; multi-select checkbox → update bulk badge; "Exportar selecionados" builds in-memory CSV string from JSON data embedded in `<script id="score-data">` tag and triggers `<a download>` click
- [X] T083 [US1] Update `DashboardValidator` in `shared/generators/validator.py`: add check that `<script id="score-data">` is present when RETEN-001 is ready; add check that `canvas` elements exist for every `EmbeddedChart.chart_id`; add check that `data:text/csv;base64,` URIs are non-empty
- [X] T084 [US1] Smoke test (manual): generate dp-pet-001 with RETEN-001 ready; apply "Critical" filter in browser → count matches synthetic data; select 3 rows → badge shows "3 clientes"; export CSV → open and verify columns; click win-back segment "Reativação prioritária" export → file downloads

**Checkpoint**: US1 complete — fully actionable churn dashboard with filterable score table and win-back pipeline

---

## Phase 4: User Story 2 — Key Findings Overview (Priority: P1)

**Goal**: KPI strip on the overview page shows top metric per contracted task with time window, delta, and semantic color. Non-technical executive reads top finding per task in under 60 seconds.

**Independent Test**: Open dp-pet-001 dashboard overview page. Without scrolling below the fold: identify churn rate + its week delta (colored correctly: rising = red), best LTV channel, and data readiness verdict. All KPI cards show time window below the value.

- [X] T085 [P] [US2] Create `shared/templates/client-dashboard/modules/overview.html.j2`: KPI strip (4 cards max, one per contracted task, top metric each); task summary card grid (one card per contracted task: title, KPI, delta, status badge; click navigates to module page); uses `_macros.html.j2` `kpi_card` macro
- [X] T086 [P] [US2] Create `shared/templates/client-dashboard/modules/_macros.html.j2`: `kpi_card(label, value, delta, delta_direction, time_window, source_tooltip)` macro — label 9px caps muted, value 28px Fraunces, delta with semantic color (green = good drop / red = bad rise per `delta_direction`), time window 10px very muted, hover triggers `<span class="tooltip">` with source + date
- [X] T087 [P] [US2] Implement `shared/generators/builders/overview_builder.py`: builds `list[KpiCard]` (new inner TypedDict: `label`, `value_str`, `delta_str`, `delta_direction: Literal["positive","negative","neutral"]`, `time_window`, `source_label`, `source_date`) — one card per contracted task by reading the task's primary `InsightMetric`; also builds `list[TaskSummaryCard]` (task_id, label, status, kpi_primary, delta, href anchor)
- [X] T088 [US2] Update root `dashboard.html.j2` to include `overview.html.j2` as the default visible page (other module pages hidden by default); update Jinja2 context to include `overview` data from `OverviewBuilder`
- [X] T089 [US2] Update all 5 module templates to render inline insight metrics using the `kpi_card` macro from `_macros.html.j2` (replacing any raw HTML metric display from old templates): `mod-diag.html.j2`, `mod-reten-ecomm.html.j2`, `mod-aquis001.html.j2`, `mod-aquis002.html.j2`, `mod-expan001.html.j2`
- [X] T090 [US2] Smoke test (manual): open dp-pet-001 with all tasks ready; verify KPI strip shows 3 cards on overview; hover each KPI card tooltip shows source system + date; confirm churn rate delta is red when synthetic data shows increase

**Checkpoint**: US1 + US2 complete — overview page + actionable churn module both functional

---

## Phase 5: User Story 3 — Module Navigation (Priority: P2)

**Goal**: Sidebar shows only contracted task modules. Clicking a sidebar link shows that module's page, hides others. Active link is visually indicated. Global filters in sidebar persist across navigation.

**Independent Test**: Open dp-pet-001 dashboard. Sidebar shows: Visão Geral, Churn & Retenção, Cohort por Canal, Diagnóstico de Dados — and nothing else. Click "Cohort por Canal" → its page becomes visible, sidebar link is highlighted. No page reload. At 768px: sidebar collapses to top nav.

- [X] T091 [P] [US3] Create `shared/templates/client-dashboard/modules/sidebar.html.j2`: fixed 220px sidebar with logo placeholder, last-analysis line (from `DataFreshnessMetadata.last_run`), navigation list (contracted tasks only, using `contracted_tasks` guard), global filter section (period toggle buttons, channel dropdown chip, segment dropdown chip)
- [X] T092 [US3] Add client-side page router JavaScript to root `dashboard.html.j2`: each sidebar nav link has `data-page="<module-id>"`; click hides all `.page-section` elements, shows targeted one, updates `aria-current` on nav link, updates `document.title`, pushes `?page=<id>` to `history.pushState` for URL sync; on load, reads `?page=` param to restore active module
- [X] T093 [US3] Update root template layout: add `<div class="layout">` with `<aside class="sidebar">` (includes sidebar.html.j2) and `<main class="content">` (contains all module pages as `.page-section` divs, each with `id="page-<module-id>"`); overview is default active page
- [X] T094 [US3] Implement responsive breakpoint in `dashboard.css`: at ≤768px, sidebar collapses to horizontal top nav (flex row, scrollable); `.page-section` goes full width; add hamburger toggle button for sidebar at ≤768px if sidebar overflows
- [X] T095 [US3] Smoke test (manual): open dp-pet-001; verify sidebar shows only contracted modules; click each link; verify URL updates; refresh page with `?page=churn` in URL → churn module loads directly; test at 768px viewport

**Checkpoint**: US1 + US2 + US3 complete — navigable multi-module dashboard with sidebar

---

## Phase 6: User Story 4 — Data Freshness Indicator (Priority: P2)

**Goal**: Global header shows freshness status (Updated / Attention / Stale / Processing) with color dot. Hovering opens tooltip with per-source last-updated dates, next scheduled run, and model versions. Score coverage % shown when <100%.

**Independent Test**: Generate dashboard from `dashboard_meta.json` with `last_run` = 10 days ago. Open header → indicator dot is amber, label reads "Atenção". Hover → tooltip shows each source with its last extract date, `Próxima análise: [date]`, and `Score cobre 97% dos clientes ativos`.

- [X] T096 [P] [US4] Create `shared/generators/builders/freshness_builder.py`: reads `DataFreshnessMetadata`, computes `freshness_status` by comparing `last_run` to today using task cadence (weekly/monthly from `cases.yaml`); returns enriched object with `status`, `status_label` (PT-BR), `status_color_var` (CSS variable name), `tooltip_lines: list[str]`
- [X] T097 [P] [US4] Create `shared/templates/client-dashboard/modules/header.html.j2`: global header bar (all pages); freshness dot + label using `status_color_var`; analysis date + sources one-liner; period selector toggle buttons (Semana / Mês / 12 semanas / Personalizado); `<div class="tooltip-content">` with per-source table (source name, system, date), next run, model versions, score coverage warning (if <100%)
- [X] T098 [US4] Wire `freshness_builder` into `build_context()` in `DashboardGenerator`; ensure `header.html.j2` is included in root template above all page sections
- [X] T099 [US4] Add freshness tooltip JavaScript to root template: tooltip appears on hover/focus of freshness indicator; accessible via keyboard (not just mouse); tooltip content is rendered server-side (no AJAX); add `aria-label` with the full source list for screen readers
- [X] T100 [US4] Update `DashboardValidator`: add check that header includes a freshness indicator element with a `data-status` attribute (`updated`/`attention`/`stale`/`processing`); add check that `dashboard_meta.json` was read and `last_run` field is non-empty in rendered output

**Checkpoint**: US1 + US2 + US3 + US4 complete — dashboard communicates data currency to clients

---

## Phase 7: User Story 5 — 12-Week Trend Charts (Priority: P2)

**Goal**: Churn trend chart shows 12 weeks of risk % + MRR at risk on dual axis, toggleable. Retention curve shows M1–M12 per channel, channels toggleable. AQUIS-001 shows Hot+Warm pipeline evolution. Charts use Chart.js.

**Independent Test**: Open RETEN-001 churn section. Trend chart renders with 12 labeled weeks on X-axis (S-11 … Esta sem.), two Y-axes, hover tooltip shows "Semana de X a Y". Toggle to "MRR em risco" → primary series updates. Toggle "Solo critical" → only critical-tier contribution shown. AQUIS-002 retention curve shows 6 channel lines, each toggleable via legend click.

- [X] T101 [P] [US5] Rewrite `shared/generators/builders/charts/reten_charts.py` to add `build_churn_trend_chart(trend_points: list[TrendPoint]) → EmbeddedChart`: produces Chart.js line config with dual Y-axes (left: % at risk area fill, right: MRR at risk dashed line), `S-11…Esta sem.` X labels, custom tooltip showing date range, dark-palette colors; also add separate critical-only dataset (hidden by default, toggled via JS)
- [X] T102 [P] [US5] Rewrite `shared/generators/builders/charts/aquis002_charts.py`: add `build_retention_curve_chart(channels: list[CohortChannel]) → EmbeddedChart` — Chart.js line config, one dataset per channel (max 6), M1–M12 X labels, reference line at base average; add `build_ltv_table_chart(channels) → EmbeddedChart` (grouped bar D30/D90/D180/D365, one group per channel)
- [X] T103 [P] [US5] Rewrite `shared/generators/builders/charts/aquis001_charts.py`: add `build_pipeline_evolution_chart(trend_points: list[TrendPoint]) → EmbeddedChart` — Chart.js stacked area (hot + warm) with line overlay for conversion rate; 12-week X labels matching RETEN format
- [X] T104 [P] [US5] Rewrite `shared/generators/builders/charts/expan001_charts.py`: add `build_pareto_chart(segments: list[RFMSegment]) → EmbeddedChart` — Chart.js line chart with two datasets (cumulative % revenue, reference 45° line); keep LTV 12m vs. 24m grouped bar; keep stacked bar for segment size + revenue
- [X] T105 [US5] Add trend chart toggle JavaScript to `mod-reten-ecomm.html.j2`: three toggle buttons (% em risco / Número absoluto / MRR em risco) each call `chart.data.datasets[i].hidden = ...` and `chart.update()`; tier toggle buttons similarly; state persists in `data-*` attributes
- [X] T106 [US5] Update `mod-reten-ecomm.html.j2` to include the 12-week trend chart above the risk distribution chart; update `mod-aquis002.html.j2` to include retention curve; update `mod-aquis001.html.j2` to include pipeline evolution
- [X] T107 [US5] Update `shared/generators/builders/task_builder.py` to dispatch `read_churn_history`, `read_cohort_by_channel` and wire results into `TaskSection.churn_trend`, `TaskSection.cohort_channels`; dispatch chart builders for trend charts
- [X] T108 [US5] Smoke test (manual): open dp-pet-001 with RETEN-001 ready; verify trend chart renders with 12 weeks of data; toggle buttons work without page reload; hover tooltip shows date range; open dp-saas-001 → check AQUIS-001 pipeline evolution chart renders

**Checkpoint**: US1–US5 complete — full analytical dashboard with trend exploration

---

## Phase 8: User Story 6 — Filters & Persistence (Priority: P3)

**Goal**: Global filters (channel, segment, period) propagate to all visible module data. Active filters persist as chips. State survives navigation and page reload via localStorage + URL params.

**Independent Test**: Apply "Instagram" channel filter. Score table shows only Instagram-acquired customers; LTV chart updates to that channel's data; chip is visible as active. Navigate to cohort page → chip still visible. Reload page → chip still active. Apply second filter → "Limpar tudo" button appears.

- [X] T109 [US6] Implement filter state manager JavaScript module embedded in root template: `FilterState` object with `{ period, channel, segment, cs_owner }`; `apply()` function serializes to localStorage key `dash-filters-<case_id>` and URL query params; `restore()` reads localStorage on page load; `onChange` event dispatched to all `.filterable` elements
- [X] T110 [US6] Implement filter propagation in each module template: add `data-filter-key` attributes to filterable rows in score tables; subscribe to `FilterState.onChange` event, hide/show rows matching active filters; add channel filter guard to LTV table (AQUIS-002: show only rows matching channel filter)
- [X] T111 [US6] Update sidebar filter controls in `sidebar.html.j2`: period toggle buttons call `FilterState.set('period', value)`; channel dropdown chip shows active channel as chip text + X button; segment dropdown shows similarly; "Limpar todos" button appears when ≥2 filters active, calls `FilterState.clear()`
- [X] T112 [US6] Add URL sync: `FilterState.apply()` calls `history.replaceState` with serialized filter params (`?period=weekly&channel=instagram`); on load, `FilterState.restore()` prefers localStorage but falls back to URL params (for shareable filter links)
- [X] T113 [US6] Smoke test (manual): apply channel filter → navigate away → verify filter chip visible on return; apply 2 filters → "Limpar todos" appears; share URL with filter params → load in new tab → filters restored

**Checkpoint**: All 6 user stories complete — full interactive dashboard with persistent filters

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: DIAG-001 rich content, EXPAN-001 segment grid, complete validator, end-to-end test for all 3 cases, quickstart update.

- [X] T114 [P] Rewrite `shared/templates/client-dashboard/modules/mod-diag.html.j2`: replace placeholder with full DIAG-001 spec content: source scorecard table (Completude/Consistência/Temporalidade/Granularidade/LGPD/Nota columns, colored by score), gap list (Blocker/Risk/Info badges + description + impact + recommendation), task viability matrix (task × Viável/Condicional/Inviável com motivo)
- [X] T115 [P] Rewrite `shared/templates/client-dashboard/modules/mod-expan001.html.j2`: segment grid (7 cards arranged in CSS grid, each card has segment name, % of base, customer count, LTV 12m/24m, recommended action; card click opens `<dialog>` detail panel with channel/category/email behavior stats); Pareto chart canvas; LTV projection bar chart canvas
- [X] T116 [P] Rewrite `shared/templates/client-dashboard/modules/mod-aquis002.html.j2`: full LTV table (channel, D30, D90, D180, D365, CAC, payback, quality stars ★★★); toggle absolute/relative LTV (index where mean = 1.0); budget reallocation table (channel, current budget, suggested budget, delta %, expected LTV impact); "Exportar recomendação" CSV button
- [X] T117 [P] Rewrite `shared/templates/client-dashboard/modules/mod-aquis001.html.j2`: SDR queue tabs (Hot/Warm/Nurture/Suppress) with count badges and week-over-week delta; lead table per tab (company, contact, score %, top signal, SLA, action, days in CRM); lead score CSV export button; pipeline evolution chart canvas
- [X] T118 Update `DashboardValidator` with final set of checks: Chart.js bundle present exactly once; canvas count matches EmbeddedChart list length; `data-status` attribute present on freshness indicator; no `http://` references; file size < 5MB; `<section id="diag-001">` present; non-contracted task sections absent
- [X] T119 [P] Update case wrapper scripts (`cases/dp-pet-001/src/generate_client_dashboard.py`, dp-moda-001, dp-saas-001) to call `FreshnessBuilder` and pass `freshness` to context; confirm `dashboard_meta.json` path referenced correctly per case
- [X] T120 [P] Write pytest test cases in `tests/generators/test_dashboard_generator.py` for new entities: (a) `read_churn_history` returns correct `TrendPoint` count from synthetic fixture; (b) `FreshnessBuilder` returns `attention` status when `last_run` = 8 days ago; (c) `WinBackBuilder` returns 5 segments; (d) `FilterState` JS integration test (validate `<script id="score-data">` JSON is valid in rendered HTML)
- [X] T121 Run end-to-end generation for all 3 cases against demo-mode synthetic data: `python shared/generators/dashboard_generator.py --case-id dp-pet-001`, dp-moda-001, dp-saas-001; open each in Chrome + Firefox; confirm `DashboardValidator.validate()` returns no violations; confirm file sizes < 5MB
- [X] T122 [P] Accessibility audit: verify all `<canvas>` elements have `role="img"` + `aria-label` with key data values; verify score table has `<caption>`, `scope` on headers; verify all interactive elements are keyboard-focusable; verify freshness tooltip accessible via keyboard
- [X] T123 [P] Update `specs/003-client-case-dashboard/quickstart.md` with any corrections discovered during implementation (exact dependency versions, asset file sizes, troubleshooting notes)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Design System)**: No dependencies — start immediately; T064–T068 mostly parallel after T064
- **Phase 2 (Data Layer)**: Depends on Phase 1; T069 first then T070–T073 parallel
- **Phase 3 (US1)**: Depends on Phase 2; T075–T077 parallel, then T078–T082 sequential per template, T083, T084
- **Phase 4 (US2)**: Depends on Phase 2; T085–T087 parallel, then T088 → T089 → T090
- **Phase 5 (US3)**: Depends on Phase 2; T091 parallel, then T092 → T093 → T094 → T095
- **Phase 6 (US4)**: Depends on Phase 2; T096–T097 parallel, then T098 → T099 → T100
- **Phase 7 (US5)**: Depends on Phase 2 + Phase 3 templates; T101–T104 parallel, then T105 → T106 → T107 → T108
- **Phase 8 (US6)**: Depends on Phases 3–7; T109 → T110 → T111 → T112 → T113
- **Phase 9 (Polish)**: Depends on Phases 3–8; T114–T117 parallel, then T118 → T119–T120 parallel → T121 → T122–T123 parallel

### User Story Dependencies

- **US1 (P1)**: Requires Phase 1 + Phase 2 — blocks nothing in US2–US6
- **US2 (P1)**: Requires Phase 2; can run in parallel with US1 (different templates)
- **US3 (P2)**: Requires Phase 2; can run in parallel with US1 and US2
- **US4 (P2)**: Requires Phase 2; can run in parallel with US1–US3
- **US5 (P2)**: Requires Phase 3 templates (reuses module template structure)
- **US6 (P3)**: Requires Phases 3–7 complete (filters need all modules to be renderable)

---

## Parallel Example: Phase 2 (Data Layer)

```bash
# After T069 completes, all readers can be written simultaneously:
Task: "Parquet reader in readers/parquet_reader.py"         # T070
Task: "Meta reader in readers/meta_reader.py"               # T071
Task: "Win-back reader in readers/winback_reader.py"        # T072

# After Phase 2 completes, US1 chart builders in parallel:
Task: "RETEN chart builders (Chart.js) in charts/reten_charts.py"    # T075
Task: "Win-back builder in builders/winback_builder.py"               # T076
Task: "Score records reader update in readers/qa_readers.py"          # T077
```

---

## Implementation Strategy

### MVP First (US1 + Phase 1–3 only)

1. Complete Phase 1: Design System Migration (T064–T068)
2. Complete Phase 2: Foundational Data Layer (T069–T074)
3. Complete Phase 3: US1 — Churn Action Flow (T075–T084)
4. **STOP and VALIDATE**: Score table filters work; CSV export produces correct file; win-back pipeline shows 5 segments
5. Deliver: clients can take immediate action from churn data

**MVP task count**: 21 new tasks (Phases 1–3, T064–T084)

### Incremental Delivery

1. MVP (Phases 1–3): Actionable churn table + win-back pipeline
2. Add US2 (Phase 4): Overview KPI strip + per-task key findings
3. Add US3 (Phase 5): Sidebar navigation → polished multi-module UX
4. Add US4 (Phase 6): Freshness indicator → data credibility layer
5. Add US5 (Phase 7): 12-week trend charts → analytical depth
6. Add US6 (Phase 8): Filters + persistence → diagnostic tool
7. Polish (Phase 9): Full DIAG/EXPAN/AQUIS templates, end-to-end validation

### Parallel Opportunities Summary

| Phase | Parallel tasks |
|-------|---------------|
| Phase 1 | T065, T066, T067 (after T064) |
| Phase 2 | T070, T071, T072 (after T069) |
| Phase 3 | T075, T076, T077 |
| Phase 4 | T085, T086, T087 |
| Phase 7 | T101, T102, T103, T104 |
| Phase 9 | T114, T115, T116, T117, T119, T120 |

---

## Notes

- [P] tasks write to different files — no merge conflicts when run concurrently
- [Story] labels map directly to spec.md user stories (US1–US6) for traceability
- No test tasks per story (not requested in spec); pytest additions are in Phase 9
- Chart.js bundle MUST be embedded exactly once in `<head>` — chart configs are JSON, not HTML divs
- All client-side JS (filter state, page router, table behavior) is vanilla JS inline in the template — no external framework
- `DashboardValidator` is the final gate before `write()` — any violation raises `OutputValidationError`
- Filter state uses `localStorage` for persistence and URL params for shareability — both paths must be tested
- The `_macros.html.j2` KPI card macro is the single source of truth for KPI display — no raw HTML metric display in module templates
- Commit after each phase checkpoint; validate in browser before marking checkpoint complete
