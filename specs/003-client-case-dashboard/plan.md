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
- `jinja2` — HTML templating (conditional sections per task set)
- `plotly` — interactive embedded charts (offline mode, no CDN)
- `pandas` — reading CSV score files and cohort data
- `pyyaml` — reading `tracker/cases.yaml` for timeline data
- `pytest` — test suite

**Storage**: File-based — reads from `cases/{case-id}/qa/`, `cases/{case-id}/outputs/`, `tracker/cases.yaml`; writes to `cases/{case-id}/outputs/dashboard_client.html`

**Testing**: pytest — unit tests for data readers, integration test that generates a dashboard from synthetic fixtures and validates structure

**Target Platform**: Any modern browser (Chrome, Firefox, Safari) at 1280px desktop and 768px tablet. Dashboard file is static HTML with embedded assets — no server required.

**Project Type**: Generator script (Python → self-contained HTML)

**Performance Goals**: Dashboard generation completes in under 5 minutes; output file size under 5MB

**Constraints**:
- Self-contained HTML: all JS, CSS, and chart data embedded inline — no external CDN or network call
- Case isolation: generator only reads from the specified `case_id` directory
- Gate dependency: generator MUST only run after QA Gate 4 passes for all targeted tasks
- Output is read-only: no interactive data input from the client side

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
├── templates/
│   └── client-dashboard/
│       ├── dashboard.html.j2          # root Jinja2 template
│       ├── styles/
│       │   └── main.css               # embedded stylesheet (minimalist)
│       └── components/
│           ├── header.html.j2         # case header + status badge
│           ├── nav.html.j2            # task navigation tabs
│           ├── task-diag.html.j2      # DIAG-001 section
│           ├── task-reten.html.j2     # RETEN-001 section
│           ├── task-aquis001.html.j2  # AQUIS-001 section (SaaS)
│           ├── task-aquis002.html.j2  # AQUIS-002 section (Pet)
│           ├── task-expan001.html.j2  # EXPAN-001 section (Moda)
│           └── timeline.html.j2       # project timeline section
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

**Structure Decision**: Shared generator in `shared/generators/` with Jinja2 templates in `shared/templates/client-dashboard/`. Each case has a thin wrapper in `cases/{case-id}/src/` following the existing `run_*.py` convention. Output always goes to `cases/{case-id}/outputs/dashboard_client.html`.

---

## Complexity Tracking

No constitution violations — section not required.
