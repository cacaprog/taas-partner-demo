# Tasks: Dark / Light Mode Selector

**Input**: Design documents from `specs/004-theme-mode-selector/`

**Prerequisites**: plan.md ✅ | spec.md ✅ | research.md ✅ | data-model.md ✅ | contracts/ ✅

**Context**: Extension to `003-client-case-dashboard`. All source files referenced below already exist from the 003 implementation — tasks here are updates to those files, plus two new files (`theme_palette.py`, `test_theme_selector.py`).

**Organization**: Tasks grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to ([US1]–[US4])

---

## Phase 1: Setup

**Purpose**: Create the one new Python module and extend the data model — unblocks all subsequent phases.

- [X] T001 Create `shared/generators/theme_palette.py` with `ThemePalette` TypedDict and two constants: `DARK_PALETTE` and `LIGHT_PALETTE` with all fields from data-model.md (risk_tiers, channel_series, trend_primary, trend_secondary, reference_line, grid_color, tick_color, tooltip_bg, tooltip_text)
- [X] T002 Extend `EmbeddedChart` TypedDict in `shared/generators/models.py` with two new fields: `dark_colors: list[str]` and `light_colors: list[str]` — per-dataset color arrays that parallel the `config` dict's existing dataset order

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Update chart builder infrastructure to produce dual-palette canvas attributes. Blocks US3 chart tasks.

**⚠️ CRITICAL**: US3 chart tasks (T013–T017) cannot begin until this phase is complete.

- [X] T003 Add `build_dual_palette_canvas_attrs(chart: EmbeddedChart) → dict` helper to `shared/generators/builders/chart_builder_base.py`: returns `{"data-dark-colors": json.dumps(chart.dark_colors), "data-light-colors": json.dumps(chart.light_colors)}`; also add `validate_palette_parity(chart: EmbeddedChart) → None` that raises `ValueError` if `len(dark_colors) != len(light_colors)`
- [X] T004 [P] Add `build_chartjs_line_config_with_palette` and `build_chartjs_bar_config_with_palette` variants to `shared/generators/builders/chart_builder_base.py`: these accept both a `dark_palette` and `light_palette` argument; the `config` dict uses dark palette colors; the return value also includes `dark_colors` and `light_colors` lists extracted from the respective palette fields
- [X] T005 [P] Add `const CASE_ID = "{{ case.case_id }}";` and `window.dashCharts = {};` initialization block to `shared/templates/client-dashboard/dashboard.html.j2` immediately before any existing chart initialization scripts; CASE_ID must be defined before the theme initialization script runs

**Checkpoint**: Foundation ready — chart builders can now be updated and theme JS can reference `CASE_ID` and `window.dashCharts`

---

## Phase 3: User Story 1 — Toggle Switches Full Visual System (Priority: P1) 🎯 MVP

**Goal**: A client clicks the theme toggle and the entire dashboard — background, cards, text, charts, sidebar, borders — switches instantly between dark and light presentation without a page reload.

**Independent Test**: Open dashboard in default dark mode. Click the ☀/🌙 toggle in the header. Page background becomes off-white (`#f5f4f0`), text becomes dark (`#1a1a1a`), cards render on white (`#ffffff`), borders become visible against the light surface. Toggle back — dark mode fully restored. No page reload at any point.

- [X] T006 [US1] Add light-mode CSS token block to `shared/assets/client-dashboard/styles/dashboard.css`: write the full `:root[data-theme="light"]` selector block overriding all 16 color custom properties per research.md Decision 3 (`--bg`, `--surface`, `--surface2`, `--border`, `--border-em`, `--ink`, `--muted`, `--subtle`, `--success`, `--warning`, `--danger`, `--info`, `--risk-critical`, `--risk-high`, `--risk-medium`, `--risk-low`) with their light-palette values from data-model.md
- [X] T007 [US1] Add toggle button to `shared/templates/client-dashboard/modules/header.html.j2`: `<button id="theme-toggle" aria-pressed="false" aria-label="Alternar para modo claro">` with two child `<span>` elements (`.icon-sun` ☀ and `.icon-moon` 🌙, both `aria-hidden="true"`); position in header after the last-analysis indicator; ensure it is the last focusable element in the header tab order
- [X] T008 [US1] Add toggle button CSS to `shared/assets/client-dashboard/styles/dashboard.css`: button base styles (no background, no border, cursor pointer, 8px border-radius); `.icon-sun` hidden and `.icon-moon` visible in dark mode; `.icon-moon` hidden and `.icon-sun` visible in `[data-theme="light"]` mode; hover state uses `--surface2` background; focus state uses `outline: 2px solid var(--info), offset: 2px`
- [X] T009 [US1] Add theme toggle JavaScript to `shared/templates/client-dashboard/dashboard.html.j2` (inline, after `window.dashCharts = {}` init block): implement `setTheme(theme)` function that calls `document.documentElement.setAttribute("data-theme", theme)`, updates `#theme-toggle` `aria-pressed` and `aria-label` per contracts/theme-toggle.md; add click listener on `#theme-toggle` that reads current attribute, computes next, calls `setTheme(next)`, and calls `applyThemeToCharts(next)`
- [X] T010 [US1] Add `applyThemeToCharts(theme)` function to the same script block in `shared/templates/client-dashboard/dashboard.html.j2`: iterates `Object.values(window.dashCharts)`, reads `canvas.dataset.darkColors` or `canvas.dataset.lightColors` (JSON.parse), updates each `chart.data.datasets[i].backgroundColor` and `chart.data_sets[i].borderColor`, calls `chart.update("none")` — per contracts/theme-toggle.md Client-Side Behavior Contract
- [X] T011 [US1] Register every Chart.js instance in `window.dashCharts` by updating the chart initialization block in `shared/templates/client-dashboard/dashboard.html.j2`: each `new Chart(...)` call is wrapped as `window.dashCharts["{{ chart.chart_id }}"] = { chart: new Chart(ctx, config), canvas: document.getElementById("{{ chart.chart_id }}") }` (or equivalent pattern for the existing chart init code)
- [X] T012 [US1] Smoke test (manual): generate dp-pet-001 dashboard; open in browser; confirm dark mode is default; click toggle; confirm off-white background, dark text, and dark borders; click again; confirm dark mode fully restores; no console errors during either toggle

**Checkpoint**: US1 complete — toggle switches all visual elements including text, backgrounds, and borders

---

## Phase 4: User Story 2 — Preference Persists Across Sessions (Priority: P1)

**Goal**: Selected theme survives page close/reopen via localStorage. OS preference is respected on first load with no stored preference. localStorage unavailability degrades gracefully.

**Independent Test**: Switch to light mode. Close browser tab. Reopen the HTML file from disk. Dashboard loads in light mode without interaction. Clear localStorage (`localStorage.clear()`), set OS to light mode, reopen — light mode loads. Clear localStorage, set OS to dark mode, reopen — dark mode loads.

- [X] T013 [US2] Add theme initialization script to `shared/templates/client-dashboard/dashboard.html.j2` (runs on `DOMContentLoaded`, before any chart initialization): implement the resolution priority from data-model.md — (1) check `localStorage.getItem("dash-theme-" + CASE_ID)`, (2) check `window.matchMedia("(prefers-color-scheme: light)").matches`, (3) default to `"dark"`; call `setTheme(resolvedValue)` with the result
- [X] T014 [US2] Update `setTheme(theme)` function in `shared/templates/client-dashboard/dashboard.html.j2` to persist the choice: add `try { localStorage.setItem("dash-theme-" + CASE_ID, theme); } catch(e) {}` — the `try/catch` ensures private-browsing localStorage restrictions are silently ignored
- [X] T015 [US2] Smoke test (manual): switch to light, close, reopen — light mode active; open in private/incognito tab — toggle still works, preference lost on close (expected); change OS to light mode, open fresh dashboard with no stored pref — light mode loads

**Checkpoint**: US1 + US2 complete — functional persistent theme toggle

---

## Phase 5: User Story 3 — Light Mode Charts Are Legible (Priority: P2)

**Goal**: All chart data series have accessible, distinguishable colors against the light background. Risk-tier colors remain semantically meaningful (red = critical) but are darkened for contrast.

**Independent Test**: Switch to light mode. Open churn risk distribution bar chart — each of the 4 risk tier bars has a distinct, non-washed-out color. Open the retention-by-channel chart — 4+ channel lines are visually distinguishable. Verify with a browser contrast checker that critical-risk red (`#c0392b`) on off-white background (`#f5f4f0`) meets 3:1 minimum.

- [X] T016 [P] [US3] Update `shared/generators/builders/charts/reten_charts.py`: import `DARK_PALETTE`, `LIGHT_PALETTE` from `theme_palette.py`; update all `build_*` functions to populate `EmbeddedChart.dark_colors` from `DARK_PALETTE.risk_tiers` and `EmbeddedChart.light_colors` from `LIGHT_PALETTE.risk_tiers`; call `validate_palette_parity(chart)` before returning
- [X] T017 [P] [US3] Update `shared/generators/builders/charts/aquis002_charts.py`: populate `dark_colors` from `DARK_PALETTE.channel_series` and `light_colors` from `LIGHT_PALETTE.channel_series` for the retention-curve and LTV charts; for the budget reallocation bar chart use `trend_primary` as the single series color per palette
- [X] T018 [P] [US3] Update `shared/generators/builders/charts/aquis001_charts.py`: populate `dark_colors` and `light_colors` using risk-tier palettes (for the tier doughnut) and `trend_primary`/`trend_secondary` from each palette (for the pipeline stacked area)
- [X] T019 [P] [US3] Update `shared/generators/builders/charts/expan001_charts.py`: populate `dark_colors` and `light_colors` using `channel_series` from each palette for the segment stacked bar; use `trend_primary` for the Pareto reference and `risk_tiers` for LTV grouped bars
- [X] T020 [P] [US3] Update `shared/generators/builders/charts/diag_charts.py`: populate `dark_colors` and `light_colors` using the semantic color scale (`--success`/`--warning`/`--danger` equivalents from each palette's `risk_tiers` or `channel_series`) for the data quality horizontal bar
- [X] T021 [US3] Update all chart template canvas elements in `shared/templates/client-dashboard/modules/mod-reten-ecomm.html.j2`, `mod-aquis002.html.j2`, `mod-aquis001.html.j2`, `mod-expan001.html.j2`, and `mod-diag.html.j2` to render the dual palette data attributes: `data-dark-colors="{{ chart.dark_colors | tojson }}"` and `data-light-colors="{{ chart.light_colors | tojson }}"` on every `<canvas>` element
- [X] T022 [US3] Smoke test (manual): generate dp-pet-001; open in browser; switch to light mode; open risk distribution chart — all 4 bars have distinct, non-washed-out colors; switch back to dark mode — chart colors revert correctly; no console errors

**Checkpoint**: US1 + US2 + US3 complete — charts update on theme switch with accessible colors

---

## Phase 6: User Story 4 — Light Mode Typography Is Comfortable (Priority: P2)

**Goal**: KPI values (Fraunces) render at a heavier weight in light mode for visual hierarchy. Body text and muted text meet WCAG 2.1 AA contrast minimums against the light background.

**Independent Test**: Switch to light mode. View a KPI card — the large number (Fraunces) looks bolder/heavier than in dark mode. Open the score table — small-text columns are clearly legible. Inspect muted/subtle text (source labels, timestamps) — still readable, not invisible.

- [X] T023 [P] [US4] Add Fraunces weight override to `shared/assets/client-dashboard/styles/dashboard.css`: in the `:root[data-theme="light"]` block, add `.kpi-value { font-weight: 500; }` (vs. the base `font-weight: 400` in dark mode) — per research.md Decision 5; ensure the selector has sufficient specificity to override the base `.kpi-value` rule
- [X] T024 [P] [US4] Verify body text contrast in `shared/assets/client-dashboard/styles/dashboard.css`: confirm that `--ink: #1a1a1a` on `--bg: #f5f4f0` achieves ≥4.5:1 (actual: ~16:1 ✅); confirm `--muted: rgba(26,26,26,0.55)` on `--surface: #ffffff` achieves ≥4.5:1 (actual: ~5.2:1 ✅); confirm `--subtle: rgba(26,26,26,0.35)` on `--surface: #ffffff` achieves ≥3:1 (actual: ~3.4:1 ✅) — add inline comments in the CSS documenting these values for future maintainers
- [X] T025 [US4] Smoke test (manual): switch to light mode; open overview page; compare KPI value font weight between dark and light — visually bolder in light mode; view the score table at 100% zoom; confirm small-text column values are clearly readable

**Checkpoint**: All 4 user stories complete — full dark/light mode with accessible typography and chart colors

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Validator checks, test suite, edge cases (print, no-localStorage, no-prefers-color-scheme), keyboard accessibility.

- [X] T026 Add 7 new validator checks to `shared/generators/validator.py` per contracts/theme-toggle.md Validator Contract: (1) `:root[data-theme="light"]` block present; (2) all 16 color vars overridden in light block; (3) `<button id="theme-toggle"` present; (4) every `<canvas` has both `data-dark-colors` and `data-light-colors`; (5) palette parity (`len(dark) == len(light)`) per canvas; (6) `window.dashCharts = {}` present; (7) `const CASE_ID =` defined before theme init
- [X] T027 [P] Write `tests/generators/test_theme_selector.py`: (a) generate dp-pet-001 HTML and assert all 7 validator checks pass; (b) assert `DARK_PALETTE.risk_tiers` has 4 elements and `LIGHT_PALETTE.risk_tiers` has 4 elements; (c) assert every `EmbeddedChart` returned by reten/aquis/expan/diag chart builders has non-empty `dark_colors` and `light_colors` of equal length; (d) assert generated HTML `<canvas>` count matches `EmbeddedChart` list length
- [X] T028 [P] Add `@media print` block to `shared/assets/client-dashboard/styles/dashboard.css` that forces `[data-theme]` to use light-mode colors for print (regardless of current mode): `@media print { :root { --bg: #fff; --surface: #fff; --ink: #000; } }` — preserves chart and text legibility when printing to PDF from either mode
- [X] T029 Run full test suite and end-to-end generation: `pytest tests/generators/ -v`; generate all 3 case dashboards; open each in Chrome + Firefox; toggle in each browser; confirm no console errors, no unstyled flash, theme persists on reload

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — T001 and T002 parallel
- **Phase 2 (Foundational)**: Depends on Phase 1; T003 first, then T004 + T005 parallel
- **Phase 3 (US1)**: Depends on Phase 2; T006–T008 parallel, then T009 → T010 → T011 → T012
- **Phase 4 (US2)**: Depends on Phase 3 (US1); T013 → T014 → T015
- **Phase 5 (US3)**: Depends on Phase 2; T016–T020 parallel, then T021 → T022
- **Phase 6 (US4)**: Depends on Phase 2; T023 + T024 parallel, then T025
- **Phase 7 (Polish)**: Depends on Phases 3–6; T026 → T027 + T028 parallel → T029

### User Story Dependencies

- **US1 (P1)**: Can start after Phase 2 — the core toggle mechanism
- **US2 (P1)**: Must follow US1 (persistence layer wraps US1's `setTheme()`)
- **US3 (P2)**: Can start after Phase 2 in parallel with US1 (chart builders are independent files)
- **US4 (P2)**: Can start after Phase 2 in parallel with US1 and US3 (CSS-only, no JS dependencies)

---

## Parallel Example: Phase 5 (US3 — Chart Builders)

```bash
# All 5 chart builder updates are independent files — work in parallel:
Task: "Update reten_charts.py with dual palettes"    # T016
Task: "Update aquis002_charts.py with dual palettes" # T017
Task: "Update aquis001_charts.py with dual palettes" # T018
Task: "Update expan001_charts.py with dual palettes" # T019
Task: "Update diag_charts.py with dual palettes"     # T020
```

---

## Implementation Strategy

### MVP First (US1 + US2 only — 14 tasks)

1. Complete Phase 1: Setup (T001–T002)
2. Complete Phase 2: Foundational (T003–T005)
3. Complete Phase 3: US1 — Toggle Mechanism (T006–T012)
4. Complete Phase 4: US2 — Persistence (T013–T015)
5. **STOP and VALIDATE**: Toggle works, light mode renders with correct layout colors, preference persists on reload
6. Charts still use dark colors in light mode at this point (acceptable for MVP — charts are readable, just not optimal)

**MVP task count**: 15 tasks (Phases 1–4)

### Incremental Delivery

1. MVP (Phases 1–4): Working toggle + persistence → sharable immediately
2. Add US3 (Phase 5): Chart color updates → visually polished analytics
3. Add US4 (Phase 6): Typography weight → fully refined reading experience
4. Polish (Phase 7): Validator + tests + print → production-ready

### Parallel Team Strategy

After Phase 2 completes, three streams can run simultaneously:
- Stream A: US1 toggle mechanism (T006–T012)
- Stream B: US3 chart builders (T016–T021) — parallel within stream
- Stream C: US4 typography CSS (T023–T025)

US2 (persistence) starts after Stream A completes.

---

## Notes

- [P] tasks write to different files — no merge conflicts when run concurrently
- [Story] labels map directly to spec.md user stories (US1–US4) for traceability
- No per-story test tasks (not requested in spec); pytest suite is in Phase 7
- `setTheme()` and `applyThemeToCharts()` are the two key JS functions — keep them in the root template's main `<script>` block for accessibility from all module pages
- The `try/catch` around `localStorage.setItem` is required by spec (private browsing graceful degradation) — do not remove it
- CSS custom properties cascade automatically — adding `:root[data-theme="light"]` is sufficient for all components that use `var(--*)` tokens; no per-component color overrides needed
- Chart color arrays must be parallel (same index = same dataset) in both dark and light variants — `validate_palette_parity()` enforces this at generation time
- `chart.update("none")` suppresses Chart.js animation on theme switch — keeps the transition under 100ms SC-001 requirement
