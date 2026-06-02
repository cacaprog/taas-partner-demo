# Tasks: Universal Output Template — TaaS Catalog Reports

**Input**: Design documents from `specs/008-output-template-design/`

**Tech stack**: Python 3.13, Jinja2 (existing), WeasyPrint (new), Chart.js → SVG fallback for PDF

**No test tasks included** — no TDD requirement in spec; smoke test is part of the implementation (Gate 4 integration).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: User story this task belongs to (US1–US5)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create the new directory structure and add the WeasyPrint dependency.

- [ ] T001 Create `shared/templates/output-report/styles/` and `shared/templates/output-report/macros/` directories (empty `__init__` placeholders)
- [ ] T002 Add `weasyprint` to project dependencies (`pyproject.toml` or `requirements.txt`) and verify it can be imported

**Checkpoint**: Directory structure exists; WeasyPrint importable.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core type system, CSS design tokens, and template engine extension that every user story depends on.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [ ] T003 Create `shared/generators/report_models.py` — define all TypedDicts: `ReportContext`, `PanelVerdict`, `MetricBox`, `PanelInsights`, `InsightBlockA`, `InsightBlockB`, `PredictorBar`, `PerformanceItem`, `PanelActions`, `ActionRow`, `PanelData`, `DownloadButton` with all fields and Literal types as specified in `data-model.md`
- [ ] T004 [P] Create `shared/generators/builders/content_maps/__init__.py` — define `TaskContentMap` Protocol with `task_id`, `supported_icps`, and `build(case_id)` method signature as specified in `contracts/report-context.md`
- [ ] T005 [P] Create `shared/templates/output-report/styles/report.css` — implement the full design-spec visual system: all CSS custom properties (surface, page-bg, border, border-subtle, text-primary, text-secondary, text-muted, text-label, accent-blue, accent-blue-bg, accent-amber, accent-amber-bg, bar-fill), typography scale (headline 17px/600, metric value 22px/700, panel label 10px/700 uppercase, body 12px/400), and spacing constants (panel padding 22px/28px, metric box padding 10px/16px, gap 10px, action row gap 6px, divider margin 16px)
- [ ] T006 Extend `shared/generators/template_engine.py` — add `get_report_template(name)` function that loads from `shared/templates/output-report/` with the same inlining pattern as the existing `get_template()` function (inline `report.css` and font-face CSS as Jinja2 globals)

**Checkpoint**: `report_models.py` importable; `TaskContentMap` Protocol defined; `report.css` matches design spec tokens; `get_report_template()` resolves templates from the new path.

---

## Phase 3: User Story 1 — Executive reads the Verdict at a glance (Priority: P1) 🎯 MVP

**Goal**: Render Panel 01 for AQUIS-001 (B2B SaaS) — bold headline + 3–4 metric boxes — so an executive can grasp the business finding in under 30 seconds.

**Independent Test**: Run `ReportGenerator("dp-saas-001", "AQUIS-001").render_html(context)` and confirm the output HTML contains `id="panel-verdict"`, a headline matching the `[Quantified finding]. [Implied urgency.]` formula, and exactly 3 or 4 `<div class="metric-box">` elements.

- [ ] T007 [US1] Create `shared/templates/output-report/macros/components.html.j2` — implement the `metric_box(label, value, accent)` Jinja2 macro: label line (10px, uppercase), value line (22px/700, colored by accent), panel padding and border per `report.css`
- [ ] T008 [US1] Create `shared/templates/output-report/macros/panels.html.j2` — implement the `panel_verdict(panel)` macro: renders the headline (17px/600, max-2-lines constraint via CSS) and loops `metric_box()` for each metric in `panel.metrics`; exposes `id="panel-verdict"` on the section element
- [ ] T009 [US1] Create `shared/templates/output-report/report.html.j2` — the universal shell: `<head>` with inlined `{{ css }}` and `{{ font_face_css }}`, Header section (client name, task ID + title, ICP badge in pill format with correct colors, model date), and four panel placeholders (`panel-verdict`, `panel-insights`, `panel-actions`, `panel-data`) invoking macros from `panels.html.j2` and `components.html.j2`
- [ ] T010 [US1] Create `shared/generators/builders/content_maps/aquis001_map.py` — implement `AQUIS001ContentMap.build(case_id)` returning a complete `ReportContext` for AQUIS-001; Panel 01 populated from existing pipeline artifacts (`lead_scores.csv`, QA reports): headline as "X leads estão prontos para fechar. Seu time está abordando os Y errados.", metric boxes: Hot leads count, MRR potential (suppressed if Gate 3 blocked per Protocolo 9.1), recommended SLA, suppression %
- [ ] T011 [US1] Create `shared/generators/report_generator.py` — implement `ReportGenerator.__init__(case_id, task_id)`, `build_context()` (delegates to the appropriate `TaskContentMap`), `render_html(context)` (calls `get_report_template("report.html.j2").render(**context)`); no PDF or Gate 4 yet (those come in US5)

**Checkpoint**: `ReportGenerator("dp-saas-001", "AQUIS-001").render_html(ctx)` returns valid HTML with Panel 01 containing the correct headline and metric boxes.

---

## Phase 4: User Story 2 — Operational manager reads Insights and takes action (Priority: P2)

**Goal**: Render Panels 02 and 03 — business gap above the divider, evidence below, and color-coded action rows — so the operations team knows exactly who does what by when.

**Independent Test**: Render AQUIS-001 report and confirm: Panel 02 Block A contains no model terminology; Block B shows ≤ 3 predictor bars as SVG; Panel 03 has ≤ 4 action rows; at most one row has blue border + at most one has amber border; RETEN-001 action rows include renewal urgency tags; Mid-Market/Enterprise rows note "contato humano apenas — sem automação".

- [ ] T012 [US2] Add `panel_insights(panel)` macro to `shared/templates/output-report/macros/panels.html.j2` — renders Block A (gap + impact, two-column layout), a horizontal divider (`border-subtle`), and Block B (predictor SVG bars, performance items, optional calibration note); exposes `id="panel-insights"`
- [ ] T013 [P] [US2] Add `predictor_bar(bar)` macro to `shared/templates/output-report/macros/components.html.j2` — renders a labeled horizontal `<svg>` bar at `bar.relative_importance * 100%` width using `bar-fill` color (`#1d4ed8` at 70% opacity); static SVG (no JS), compatible with WeasyPrint
- [ ] T014 [P] [US2] Add `action_row(row)` macro to `shared/templates/output-report/macros/components.html.j2` — renders one action row with: tier label + count, left border + background in blue/amber/gray per `row.color_tier`, "role · action · deadline" text, optional inline urgency tag, optional automation restriction note
- [ ] T015 [US2] Add `panel_actions(panel)` macro to `shared/templates/output-report/macros/panels.html.j2` — loops `action_row()` for each row in `panel.rows` (max 4 enforced via Jinja2 `slice(4)`); exposes `id="panel-actions"`
- [ ] T016 [US2] Extend `aquis001_map.py` — populate `panel_insights` (Block A: MQL gap description + % hot leads outside current criteria; Block B: top 3 conversion predictors from feature importance data, AUC-ROC + Precision@20% performance items) and `panel_actions` (HOT → AE immediate; WARM → SDR + nurture; NURTURE → automated sequence; SUPPRESS → gray/no action) using existing `lead_scores.csv` and QA Gate 3 report
- [ ] T017 [US2] Create `shared/generators/builders/content_maps/reten001_map.py` — implement `RETEN001ContentMap.build(case_id)` for B2B SaaS: Panel 01 (MRR at risk headline, 4 metric boxes), Panel 02 (GRR gap vs. benchmark in Block A; top 3 churn signals + AUC-ROC + Precision high-MRR in Block B), Panel 03 (CRITICAL row with renewal tag when `days_until_renewal` critical; HIGH row 24h; WIN-BACK row; SUPRIMIR gray row); `automation_restriction=True` on CRITICAL and HIGH rows

**Checkpoint**: AQUIS-001 and RETEN-001 reports render with correct Panels 02 and 03 including color-coded action rows and correct renewal urgency tags.

---

## Phase 5: User Story 3 — Cross-task navigation consistency (Priority: P3)

**Goal**: All 4 panels always present in every report for every task type; remaining content maps implemented so switching between task reports requires zero re-orientation.

**Independent Test**: Render reports for DIAG-001, AQUIS-002, EXPAN-001 and confirm all four panel IDs are present in each; panel labels (`01 · Verdict`, `02 · Insights`, `03 · Actions`, `04 · Data`) are identical across all reports; primary download button is always the leftmost blue-fill button in Panel 04.

- [ ] T018 [P] [US3] Add `panel_data(panel)` macro to `shared/templates/output-report/macros/panels.html.j2` — renders metadata line (record count, record type, integration target, model date, LGPD note), then download button row (primary button blue-fill, secondary buttons outlined, max 4 total; overflow renders "Ver todos os entregáveis" link); exposes `id="panel-data"`
- [ ] T019 [P] [US3] Create `shared/generators/builders/content_maps/diag001_map.py` — `DIAG001ContentMap.build(case_id)`: Panel 01 (data health score headline + 4 metric boxes); Panel 02 (most critical gap + business consequence in Block A, scorecard breakdown across 5 dimensions in Block B); Panel 03 (immediate gaps → medium-term remediation → no action); Panel 04 (report PDF + quality scorecard XLSX + viability PDF + remediation roadmap PDF)
- [ ] T020 [P] [US3] Create `shared/generators/builders/content_maps/aquis002_map.py` — `AQUIS002ContentMap.build(case_id)`: Panel 01 (best channel headline + 4 metric boxes including top channel by LTV/NRR, LTV gap, budget in underperforming channels, payback period); Panel 02 (budget vs. LTV allocation gap in Block A; LTV/NRR curves + payback comparison in Block B); Panel 03 (scale/maintain/reduce/flag rows); Panel 04 (cohort curves PDF + LTV table XLSX + budget matrix PDF)
- [ ] T021 [P] [US3] Create `shared/generators/builders/content_maps/expan001_map.py` — `EXPAN001ContentMap.build(case_id)` for B2B SaaS: Panel 01 (uncaptured expansion MRR headline + 4 metric boxes); Panel 02 (revenue concentration gap in Block A; segment distribution + NRR/GRR decomposed in Block B); Panel 03 (Champions → Growth → At Risk High-Value → Expansion Opportunity rows); Panel 04 (score CSV + segment map PDF + high-LTV profile PDF + report PDF)
- [ ] T022 [US3] Add `ReportGenerator.smoke_test(html)` method to `shared/generators/report_generator.py` — asserts all four panel IDs present, action row count ≤ 4, metric box count 3 or 4; returns list of violation strings (empty = pass); raises `OutputValidationError` on any violation
- [ ] T023 [US3] Register all content maps in `shared/generators/builders/content_maps/__init__.py` — `REGISTRY: dict[str, TaskContentMap]` mapping task IDs to their map instances; `ReportGenerator.build_context()` resolves the correct map from this registry

**Checkpoint**: DIAG-001, AQUIS-002, and EXPAN-001 reports all render with all 4 panels; smoke test passes for all five task types implemented so far.

---

## Phase 6: User Story 4 — ICP-appropriate language applied automatically (Priority: P4)

**Goal**: B2B SaaS and E-commerce variants of the same task produce zero cross-ICP language leakage — correct monetary unit, unit of analysis, and segment names throughout all panels.

**Independent Test**: Render AQUIS-001 for dp-saas-001 (B2B SaaS) and dp-pet-001 (E-commerce): confirm B2B SaaS output contains "conta"/"contas" and MRR formatting; E-commerce output contains "cliente"/"clientes" and LTV/receita formatting; no report contains both MRR and LTV labels; E-commerce EXPAN-001 spells out all RFM segment names in full.

- [ ] T024 [US4] Create `shared/generators/builders/icp_adapter.py` — implement `IcpAdapter.apply(context, icp)` as a pure function that: replaces monetary label format (MRR ↔ LTV/receita); replaces unit-of-analysis text (conta ↔ cliente); replaces B2B SaaS segment labels (SMB, Mid-Market, Enterprise); sets `ActionRow.automation_restriction=True` for B2B SaaS Mid-Market/Enterprise rows; sets `ActionRow.urgency_tag` when `days_until_renewal` critical; replaces E-commerce segment names with full RFM names; sets `InsightBlockB.calibration_note` for E-commerce when relevant; notes `is_subscriber` in E-commerce Panel 03 when relevant
- [ ] T025 [P] [US4] Add E-commerce variant to `aquis001_map.py` — extend `AQUIS001ContentMap.build()` to handle `icp="ecommerce"` case: headline uses customer/LTV language; metric boxes use receita not MRR; Panel 03 tiers use RFM context (HOT champions, WARM loyal, NURTURE potential loyalists, SUPPRESS hibernating/lost)
- [ ] T026 [P] [US4] Add E-commerce variant to `expan001_map.py` — `EXPAN001ContentMap.build()` for E-commerce: Panel 01 (Champions revenue share headline + LTV:CAC ratio metric); Panel 02 (revenue concentration in Block A; RFM segment distribution + top-LTV client profile in Block B with calibration note); Panel 03 (Champions → Loyal → Potential Loyalists → At Risk rows with `is_subscriber` flag where relevant)
- [ ] T027 [US4] Wire `IcpAdapter.apply()` into `ReportGenerator.build_context()` — after `TaskContentMap.build()` returns a raw context, call `IcpAdapter.apply(context, icp)` before returning; `icp` derived from `case_id` via `cases_reader.get_case()` (already in use in existing pipeline)

**Checkpoint**: dp-saas-001 AQUIS-001 report uses "conta" and MRR everywhere; dp-pet-001 AQUIS-001 report uses "cliente" and LTV/receita everywhere; no cross-contamination.

---

## Phase 7: User Story 5 — Client self-serves the operational output from Panel 04 (Priority: P5)

**Goal**: Panel 04 renders download buttons (primary = operational file, max 4 total) and the report can be exported as PDF via WeasyPrint, completing the self-service loop.

**Independent Test**: Render AQUIS-001 report and confirm: Panel 04 contains exactly one blue-fill primary button (label "Score file (.csv)"); max 4 buttons total; LGPD note present in metadata line. Then call `ReportGenerator.render_pdf()` and confirm a valid PDF file is written to `cases/{case_id}/outputs/` without rendering errors.

- [ ] T028 [US5] Implement `ReportGenerator.render_pdf(html, output_path)` in `shared/generators/report_generator.py` — calls `weasyprint.HTML(string=html).write_pdf(output_path)`; raises `OutputValidationError` if WeasyPrint raises an exception, wrapping the error message
- [ ] T029 [US5] Implement `ReportGenerator.write(html, output_suffix)` in `shared/generators/report_generator.py` — calls `smoke_test(html)`; on pass, writes HTML to `cases/{case_id}/outputs/report_{task_id}.html`; calls `render_pdf()` to write `cases/{case_id}/outputs/report_{task_id}.pdf`; raises `OutputValidationError` on any failure
- [ ] T030 [US5] Extend `shared/validators/gate4.py` — add smoke test call for the new report template: for each contracted task with status `ready` that has a `TaskContentMap` registered, call `ReportGenerator(case_id, task_id).build_context()` → `render_html()` → `smoke_test()`; include violations in Gate 4 report JSON; gate status FAILED if any smoke test violations exist
- [ ] T031 [US5] Populate Panel 04 for all five implemented content maps — ensure each `TaskContentMap.build()` returns a fully populated `PanelData` with correct buttons per task category (ML models: Score CSV + Report PDF + CRM integration; Diagnostic: Report PDF + Scorecard XLSX + Roadmap PDF; EXPAN-001: Score CSV + Segment map PDF + High-LTV profile PDF + Report PDF) and LGPD note text
- [ ] T032 [US5] Add CLI entry point to `shared/generators/report_generator.py` — `main()` function with `--case-id`, `--task-id`, `--output-dir`, `--dry-run` args; mirrors `dashboard_generator.py` CLI pattern; prints report path on success

**Checkpoint**: Full report pipeline runs end-to-end: `python -m shared.generators.report_generator --case-id dp-saas-001 --task-id AQUIS-001` writes both HTML and PDF to `cases/dp-saas-001/outputs/`; Gate 4 smoke test passes for all ready tasks.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: ICP badge rendering, metric suppression edge cases, header correctness, and final validation across all case/task combinations.

- [ ] T033 [P] Implement ICP badge rendering in `report.html.j2` Header — B2B SaaS badge: blue tint (`#eff6ff` bg / `#1d4ed8` text); E-commerce badge: green tint (`#f0fdf4` bg / `#166534` text); both in pill format matching the design spec
- [ ] T034 [P] Implement metric suppression state in `components.html.j2` `metric_box()` macro — when `MetricBox.accent == "gray"`, render value in `text-muted` color (`#6b7280`) with no colored accent; used for Protocolo 9.1 MRR suppression and inactive metrics
- [ ] T035 [P] Add `diag001b_map.py` stub to `shared/generators/builders/content_maps/` — `DIAG001bContentMap` for Diagnóstico de Funil: Panel 01 (funnel leak stage + revenue impact headline + 4 metric boxes); Panel 02 (funnel stage gap in Block A; financial impact table + top 3 hypotheses in Block B); Panel 03 (primary gap intervention + secondary + monitoring rows); Panel 04 (funnel map PDF + gap analysis XLSX + slide deck)
- [ ] T036 Validate all rendered reports against spec panel rules — run `ReportGenerator.smoke_test()` for each of the 6 implemented task types × 2 ICPs against the three active cases (`dp-saas-001`, `dp-pet-001`, `dp-moda-001`); confirm zero violations

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 — blocks all user stories (T003–T006 must complete before T007)
- **US1 (Phase 3)**: Depends on Phase 2 — T007→T008→T009 sequential; T010 parallel with T007–T009; T011 depends on T009+T010
- **US2 (Phase 4)**: Depends on Phase 3 — T012→T015 sequential; T013 and T014 parallel with each other; T016+T017 parallel after T015
- **US3 (Phase 5)**: Depends on Phase 4 — T018–T021 parallel with each other; T022→T023 sequential after T018
- **US4 (Phase 6)**: Depends on Phase 5 — T024 first; T025+T026 parallel after T024; T027 last
- **US5 (Phase 7)**: Depends on Phase 6 — T028→T029→T030 sequential; T031 parallel with T028; T032 after T029
- **Polish (Phase 8)**: Depends on Phase 7 — T033+T034+T035 parallel; T036 last

### User Story Dependencies

- **US1 (P1)**: No dependency on other user stories — start after Foundational
- **US2 (P2)**: Extends US1 (adds to aquis001_map.py; Panel 03 macro builds on Panel 01 shell)
- **US3 (P3)**: Extends US2 (adds remaining content maps; smoke test requires Panels 01–04 all present)
- **US4 (P4)**: Extends US3 (IcpAdapter transforms contexts built by all content maps)
- **US5 (P5)**: Extends US4 (PDF export and Gate 4 integration require fully adapted contexts)

### Parallel Opportunities

- T004 + T005 (Protocol + CSS) — parallel within Phase 2
- T007 + T010 — parallel within Phase 3 (different files)
- T013 + T014 — parallel within Phase 4 (both component macros, different content)
- T016 + T017 — parallel within Phase 4 (two different content maps)
- T018 + T019 + T020 + T021 — parallel within Phase 5 (four different files)
- T025 + T026 — parallel within Phase 6 (two different content maps)
- T031 + T028 — parallel within Phase 7 (Panel 04 content vs PDF engine)
- T033 + T034 + T035 — parallel within Phase 8

---

## Parallel Example: User Story 3

```bash
# All four of these can run simultaneously:
Task T018: "Add panel_data macro to panels.html.j2"
Task T019: "Create diag001_map.py"
Task T020: "Create aquis002_map.py"
Task T021: "Create expan001_map.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (blocks everything)
3. Complete Phase 3: US1 — Panel 01 for AQUIS-001
4. **STOP and VALIDATE**: Render dp-saas-001 AQUIS-001 report; confirm executive can read verdict in under 30 seconds
5. Demo-ready for Panel 01

### Incremental Delivery

- After US1: Panel 01 renders for AQUIS-001 (executive verdict)
- After US2: Full 3-panel report for AQUIS-001 + RETEN-001 (operational usable)
- After US3: All 5 task types have all 4 panels (navigation consistent)
- After US4: B2B SaaS and E-commerce variants correct (ICP-safe)
- After US5: PDF export + Gate 4 integration (production-ready)

---

## Notes

- [P] tasks involve different files — no conflict risk
- All TypedDicts in `report_models.py` must be imported cleanly before any content map is written
- WeasyPrint renders CSS `@page` margins — add `@page { margin: 20mm; }` to `report.css` to avoid clipped PDFs
- The existing `dashboard_generator.py` and `template_engine.py` are NOT modified — new `report_generator.py` is a sibling
- Gate 4 modification (`gate4.py`) is additive — existing Gate 4 checks remain unchanged
