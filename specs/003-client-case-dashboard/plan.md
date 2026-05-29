# Implementation Plan: Client Case Dashboard

**Branch**: `003-client-case-dashboard` | **Date**: 2026-05-29 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/003-client-case-dashboard/spec.md`

---

## Summary

A Python-based generator that reads structured QA artifacts and output data from a completed case and produces a single self-contained HTML file — the client-facing dashboard. The generator is parameterized by `case_id`, adapts its sections to the contracted tasks, embeds all charts via Plotly offline mode, and is gated behind QA Gate 4. The output (`dashboard_client.html`) is placed in `cases/{case-id}/outputs/` as the primary client-facing deliverable.

---

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**:
- `jinja2` — HTML templating (conditional sections per task set, macro reuse)
- `chart.js` (v4, inlined ~200KB) — interactive charts embedded as JSON + `<canvas>` tags; offline, no CDN
- `pandas` — reading CSV score files and cohort data
- `pyarrow` — reading `.parquet` trend and cohort files
- `pyyaml` — reading `tracker/cases.yaml` for timeline and metadata
- `pytest` — test suite

**Storage**: File-based — reads from `cases/{case-id}/qa/`, `cases/{case-id}/outputs/`, `tracker/cases.yaml`; writes to `cases/{case-id}/outputs/dashboard_client.html`

**Testing**: pytest — unit tests for data readers, integration test that generates a dashboard from synthetic fixtures and validates structure

**Target Platform**: Any modern browser (Chrome, Firefox, Safari) at 1280px desktop and 768px tablet. Dashboard file is static HTML with embedded assets — no server required.

**Project Type**: Generator script (Python → self-contained HTML)

**Performance Goals**: Dashboard generation completes in under 5 minutes; output file size under 5MB (Chart.js bundle ~200KB; total budget well within target)

**Design System** (per dashboard-spec.md §6):
- Theme: dark (`--bg: #0c0c0c`, `--surface: #131313`)
- Display font: Fraunces (variable, weight 300–400, inlined as base64 woff2)
- Interface font: DM Sans (inlined as base64 woff2)
- Semantic color scale: `--success: #7db87d`, `--warning: #d4a847`, `--danger: #e05252`, `--info: #6b9fd4`
- Risk tiers: critical `#e05252`, high `#e09252`, medium `#d4c45a`, low `#7db87d`
- Spacing: 4px base system

**Constraints**:
- Self-contained HTML: all JS, CSS, font data, and chart data embedded inline — no external CDN or network call
- Case isolation: generator only reads from the specified `case_id` directory
- Gate dependency: generator MUST only run after QA Gate 4 passes for all targeted tasks
- Output is read-only: no interactive data input from the client side
- Filter persistence: implemented in the embedded JS using `localStorage` + URL query params — no server state

**Scale/Scope**: 3 case dashboards for MVP; template-driven so additional cases require no new code

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I — Spec-First | ✅ Pass | Spec written and approved before plan |
| II — Case Isolation | ✅ Pass | Generator takes `case_id` as required argument; reads only from `cases/{case_id}/`; physical isolation preserved |
| III — Traceability | ✅ Pass | Generator reads from already-structured QA artifacts; its own output is a deliverable (in `outputs/`), not a process artifact |
| IV — Deliverable Separation | ✅ Pass | `dashboard_client.html` goes into `outputs/` and is gated by QA Gate 4; no process artifacts are embedded |
| V — Computational QA | ✅ Pass | QA Gate 4 smoke test (renders without errors) already defined; generator adds a structural validation step before writing the file |
| VI — Feedback Loop | ✅ Pass | No impact on Learning Record structure; dashboard generation is a Phase 3 output step |

No violations. No complexity tracking required.

---

## Project Structure

### Documentation (this feature)

```text
specs/003-client-case-dashboard/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── dashboard-generator.md
├── quickstart.md        # Phase 1 output
└── tasks.md             # Phase 2 output (from /speckit-tasks)
```

### Source Code (repository root)

```text
shared/
├── assets/
│   └── client-dashboard/
│       ├── chartjs.min.js             # Chart.js v4 bundle, inlined at build time
│       ├── fonts/
│       │   ├── fraunces.woff2         # Fraunces variable font, base64-inlined
│       │   └── dm-sans.woff2          # DM Sans variable font, base64-inlined
│       └── styles/
│           └── dashboard.css          # full dark-theme design system (§6 of spec)
├── templates/
│   └── client-dashboard/
│       ├── dashboard.html.j2          # root Jinja2 template (sidebar + page routing)
│       └── modules/
│           ├── _macros.html.j2        # reusable macros: kpi_card, badge, data_source_tooltip
│           ├── overview.html.j2       # KPI strip + task summary cards
│           ├── header.html.j2         # freshness indicator + period selector + global filters
│           ├── sidebar.html.j2        # nav links (contracted tasks only)
│           ├── mod-diag.html.j2       # DIAG-001: scorecard table + gap list + viability matrix
│           ├── mod-reten-ecomm.html.j2  # RETEN-001 (Ecomm): trend chart + dist + score table + win-back
│           ├── mod-reten-saas.html.j2   # RETEN-001 (SaaS): MRR donut + account list + CS filter
│           ├── mod-aquis001.html.j2   # AQUIS-001 (SaaS): SDR queue tabs + pipeline chart
│           ├── mod-aquis002.html.j2   # AQUIS-002 (Ecomm): LTV table + retention curve + budget reco
│           └── mod-expan001.html.j2   # EXPAN-001: segment grid + Pareto + LTV projection
└── generators/
    └── dashboard_generator.py         # core generation logic + CLI entrypoint

cases/dp-pet-001/src/
└── generate_client_dashboard.py       # thin wrapper: case_id=dp-pet-001

cases/dp-moda-001/src/
└── generate_client_dashboard.py       # thin wrapper: case_id=dp-moda-001

cases/dp-saas-001/src/
└── generate_client_dashboard.py       # thin wrapper: case_id=dp-saas-001

tests/
└── generators/
    └── test_dashboard_generator.py    # unit + integration tests
```

**Structure Decision**: Shared generator in `shared/generators/` with Jinja2 templates in `shared/templates/client-dashboard/`. Each case has a thin wrapper in `cases/{case-id}/src/` following the existing `run_*.py` convention. Output always goes to `cases/{case-id}/outputs/dashboard_client.html`. Fonts and Chart.js are read from `shared/assets/` at build time and inlined as base64 / raw JS to satisfy the offline constraint.

---

## Complexity Tracking

No constitution violations — section not required.
