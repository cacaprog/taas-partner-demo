# Implementation Plan: Dark / Light Mode Selector

**Branch**: `004-theme-mode-selector` | **Date**: 2026-05-29 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/004-theme-mode-selector/spec.md`

---

## Summary

Extends the client case dashboard (003) with a global dark/light mode toggle. A `data-theme` attribute on the root `<html>` element drives two complete CSS token sets. Client-side JS handles toggle interaction, localStorage persistence, and OS preference detection. The Python generator is updated to embed both dark and light Chart.js color configs in each chart's `<canvas>` element so JS can swap palettes without re-generating the HTML.

---

## Technical Context

**Language/Version**: Python 3.11+ (generator changes) + vanilla ES6 JavaScript (client-side toggle)

**Primary Dependencies**:
- No new Python packages — uses existing Jinja2, Chart.js (already vendored), pandas, pyyaml
- CSS custom properties (no CSS preprocessor needed — standard browser feature)

**Storage**: `localStorage` (client-side, key: `dash-theme-<case_id>`) — no server state

**Testing**: pytest for generator-side changes (verify both color sets are embedded in rendered HTML); manual browser test for toggle, persistence, and OS detection

**Target Platform**: Same as 003 — any modern browser (Chrome, Firefox, Safari) at 1280px desktop and 768px tablet; self-contained HTML, offline-capable

**Project Type**: Extension to existing HTML generator — no new standalone scripts

**Performance Goals**: Theme switch completes in under 100ms (CSS attribute swap + Chart.js `chart.update()` calls — no page reload, no re-fetch)

**Constraints**:
- Self-contained HTML: all theme tokens and chart color configs embedded inline — no external fetch on theme change
- No re-generation needed to switch themes — both color sets are pre-embedded at generation time
- localStorage may be unavailable (private browsing) — must degrade gracefully to session-only state
- Dark mode default preserved: if no preference stored and OS not detected, dark mode is active (existing behavior)

**Scale/Scope**: Affects all 3 case dashboards (dp-pet-001, dp-moda-001, dp-saas-001); ~5 chart types per case; 1 toggle control

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I — Spec-First | ✅ Pass | Spec written and approved before plan |
| II — Case Isolation | ✅ Pass | Theme preference stored as `dash-theme-<case_id>` — each case has its own key; no cross-case state |
| III — Traceability | ✅ Pass | No new modeling decisions; purely a presentation layer — no changes to QA artifacts or score files |
| IV — Deliverable Separation | ✅ Pass | `dashboard_client.html` remains the deliverable; no new process artifacts |
| V — Computational QA | ✅ Pass | Generator-side assertion added: rendered HTML must contain both `data-dark-colors` and `data-light-colors` attributes on every `<canvas>`; `DashboardValidator` checks this |
| VI — Feedback Loop | ✅ Pass | No impact on Learning Record structure |

No violations. Complexity tracking not required.

---

## Project Structure

### Documentation (this feature)

```text
specs/004-theme-mode-selector/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── theme-toggle.md
├── quickstart.md        # Phase 1 output
└── tasks.md             # Phase 2 output (from /speckit-tasks)
```

### Source Code Changes (repository root — extension of 003)

```text
shared/assets/client-dashboard/
└── styles/
    └── dashboard.css           # ADD light-mode token set under [data-theme="light"]

shared/templates/client-dashboard/
├── dashboard.html.j2           # ADD data-theme init logic + toggle button
├── modules/
│   ├── header.html.j2          # ADD toggle button component (sun/moon icon + label)
│   └── _macros.html.j2         # UPDATE kpi_card macro to use CSS variables only
                                  (no hardcoded colors — already spec'd but verify)
shared/generators/
├── theme_palette.py            # NEW: defines dark and light Chart.js color palettes
│                               # as Python dicts; consumed by all chart builders
└── builders/
    └── charts/
        ├── reten_charts.py     # UPDATE: embed both palettes as data attributes
        ├── aquis001_charts.py  # UPDATE: same
        ├── aquis002_charts.py  # UPDATE: same
        ├── expan001_charts.py  # UPDATE: same
        └── diag_charts.py     # UPDATE: same
    └── chart_builder_base.py   # UPDATE: add build_dual_palette_canvas_attrs() helper

shared/generators/validator.py  # UPDATE: add check for dual palette attributes

tests/generators/
└── test_theme_selector.py      # NEW: pytest for dual palette embedding + toggle JS presence
```

**Structure Decision**: Entirely additive to the 003 feature directory tree. The one new Python file is `shared/generators/theme_palette.py` (palette constants only). All other changes are updates to existing files. No new case-level wrappers needed — the generator runs once and the resulting HTML supports both modes.

---

## Complexity Tracking

No constitution violations — section not required.
