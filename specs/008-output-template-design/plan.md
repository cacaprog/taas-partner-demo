# Implementation Plan: Universal Output Template — TaaS Catalog Reports

**Branch**: `008-output-template-design` | **Date**: 2026-06-02 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/008-output-template-design/spec.md`

---

## Summary

Implement a universal 4-panel report shell (Header → Verdict → Insights → Actions → Data) that renders every TaaS task report with a consistent layout and visual system. The template consumes structured context objects assembled by per-task content maps, and applies ICP differentiation rules via an adapter. Output is a self-contained HTML report and a PDF exported from it. The rendering pipeline mirrors the existing `DashboardGenerator` pattern: `ReportGenerator` → `ReportContextBuilder` → Jinja2 shell → WeasyPrint PDF.

---

## Technical Context

**Language/Version**: Python 3.13 (project default, matches `__pycache__` cpython-313 artifacts)

**Primary Dependencies**:
- Jinja2 (already used in `template_engine.py`)
- WeasyPrint (HTML→PDF; replaces pandoc for the new output template — pandoc/LaTeX is too limited for the styled 4-panel layout)
- Chart.js (already bundled in `shared/assets/client-dashboard/`)
- pandera (already used in schemas for validation)

**Storage**: File system only — output written to `cases/{case-id}/outputs/` (same convention as existing pipeline)

**Testing**: pytest (project standard via `uv run pytest`)

**Target Platform**: Linux server (same as existing pipeline); HTML output viewed at desktop resolution

**Project Type**: Rendering/reporting pipeline module within the existing TaaS execution platform

**Performance Goals**: Single report renders in under 5 seconds (HTML + PDF); no concurrent rendering required

**Constraints**:
- Must not break existing `DashboardGenerator` or any current pipeline
- All monetary/unit/segment language must pass ICP differentiation — no cross-contamination
- No more than 2 accent colors in Panel 03 action rows
- PDF must faithfully reproduce the HTML layout (no content truncation, no layout reflow)

**Scale/Scope**: 12 task types × 2 ICPs × 3 active cases = 72 potential report variants

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|---|---|---|
| I. Spec-First | ✅ PASS | spec.md and plan.md exist before any code |
| II. Case Isolation | ✅ PASS | Template is in `shared/` (read-only); output goes to `cases/{id}/outputs/` namespaced by `case_id` |
| III. Traceability | ✅ PASS | No new QA artifacts; template output is a deliverable, not a process artifact |
| IV. Deliverable vs Process | ✅ PASS | The rendered HTML/PDF is the declared client deliverable (Panel 04 primary button) |
| V. Computational QA | ⚠️ ACTION REQUIRED | The new `ReportGenerator` must be added to Gate 4 smoke test scope — a report that fails to render must block handoff |
| VI. Structured Feedback Loop | ✅ PASS | Template feature does not affect Learning Record obligations |

**Gate V action**: `ReportGenerator.smoke_test()` method must be added and called by Gate 4 validator (`shared/validators/gate4.py`).

---

## Project Structure

### Documentation (this feature)

```text
specs/008-output-template-design/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── report-context.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code

```text
shared/
├── generators/
│   ├── report_generator.py           # NEW — mirrors DashboardGenerator; CLI entry + public API
│   ├── report_models.py              # NEW — TypedDicts: ReportContext, MetricBox, ActionRow, etc.
│   ├── builders/
│   │   ├── report_context_builder.py # NEW — assembles ReportContext from pipeline artifacts
│   │   ├── icp_adapter.py            # NEW — applies ICP differentiation rules to any context
│   │   └── content_maps/             # NEW — one module per task
│   │       ├── __init__.py
│   │       ├── aquis001_map.py
│   │       ├── aquis002_map.py
│   │       ├── diag001_map.py
│   │       ├── diag001b_map.py
│   │       ├── reten001_map.py
│   │       └── expan001_map.py
│   └── validators/
│       └── gate4.py                  # MODIFIED — add ReportGenerator.smoke_test() call
├── templates/
│   └── output-report/                # NEW — template set for 4-panel reports
│       ├── report.html.j2            # Universal shell: header + 4 panels
│       ├── styles/
│       │   └── report.css            # Design-spec visual system (tokens, typography, spacing)
│       └── macros/
│           ├── panels.html.j2        # Panel-level macros (verdict, insights, actions, data)
│           └── components.html.j2    # Metric box, action row, ICP badge, bar chart
└── validators/
    └── gate4.py                      # MODIFIED — smoke test includes new report template
```

**Structure Decision**: Single project. The new code is a sibling reporting path inside the existing `shared/generators/` package. No new top-level directories. The `output-report/` template set is isolated from `client-dashboard/` so existing dashboard rendering is unaffected.

---

## Phase 0: Research

**Output**: `specs/008-output-template-design/research.md`

### Research questions

1. **PDF export approach**: The existing pipeline uses pandoc + LaTeX for Markdown-based reports (`aquis002_pdf_utils.py`, `diag001_pdf_utils.py`). The new 4-panel template is HTML/CSS-based with styled components (metric boxes, action rows, color-coded borders). Confirm WeasyPrint as the PDF backend and verify it handles the CSS tokens in the design spec (border-left colored stripes, font-face loading, inline SVG bar charts).

2. **Chart.js in PDF context**: The existing dashboard uses Chart.js (client-side JS canvas). PDF export cannot execute JavaScript. Determine how to render Panel 02 bar charts (top predictors) as static SVG or CSS-only bar elements for the PDF variant, while keeping Chart.js for the HTML version.

3. **IcpAdapter contract**: The design spec defines ICP rules as string-replacement / conditional logic (unit of analysis, metric labels, segment names). Confirm the cleanest contract: does the adapter transform the raw `ReportContext` in-place, or does each content map already produce ICP-differentiated data? (Preferred: content maps produce raw data; adapter transforms labels/values before rendering.)

4. **Gate 4 smoke test scope**: Confirm the minimum smoke-test assertion for a report: HTML renders without Jinja2 error AND contains expected panel IDs (`#panel-verdict`, `#panel-insights`, `#panel-actions`, `#panel-data`). Define failure behavior: block handoff (raise `OutputValidationError`).

---

## Phase 1: Design & Contracts

**Output**: `data-model.md`, `contracts/report-context.md`, updated `CLAUDE.md`

### Data Model (`data-model.md`)

Core entities for the report rendering pipeline:

**`ReportContext`** — root context object passed to the Jinja2 shell
- `client_name: str` — legal or commercial name
- `task_id: str` — e.g., `"AQUIS-001"`
- `task_title: str` — e.g., `"Lead Scoring"`
- `icp: Literal["b2b_saas", "ecommerce"]`
- `model_date: str` — ISO 8601, e.g., `"2026-06-02"`
- `panel_verdict: PanelVerdict`
- `panel_insights: PanelInsights`
- `panel_actions: PanelActions`
- `panel_data: PanelData`

**`PanelVerdict`**
- `headline: str` — max 2 lines; formula: `[Quantified finding]. [Implied urgency.]`
- `metrics: list[MetricBox]` — 3–4 items, never more

**`MetricBox`**
- `label: str` — max 4 words
- `value: str` — single formatted value (e.g., `"18"`, `"R$ 38.400"`, `"92%"`)
- `accent: Literal["blue", "amber", "gray", "neutral"]` — color of the value text

**`PanelInsights`**
- `block_a: InsightBlockA` — business gap (above divider)
- `block_b: InsightBlockB` — analytical evidence (below divider)

**`InsightBlockA`**
- `gap_description: str` — what is wrong or surprising vs. current state/benchmark
- `impact_description: str` — financial or operational consequence

**`InsightBlockB`**
- `predictors: list[PredictorBar]` — top signals (max 3)
- `performance_items: list[PerformanceItem]` — model metrics + benchmarks
- `calibration_note: str | None` — vertical calibration note (E-commerce only)

**`PredictorBar`**
- `label: str` — feature/signal name
- `relative_importance: float` — 0.0–1.0, drives bar width

**`PerformanceItem`**
- `label: str` — metric name
- `value: str` — formatted value
- `benchmark: str | None` — benchmark comparison string

**`PanelActions`**
- `rows: list[ActionRow]` — max 4 rows

**`ActionRow`**
- `tier_label: str` — e.g., `"HOT"`, `"CRITICAL"`, `"WIN-BACK"`
- `count: int | None` — segment count
- `role: str` — responsible party (e.g., `"AE"`, `"SDR"`, `"CS Manager"`)
- `action: str` — what to do
- `deadline: str` — by when (e.g., `"hoje"`, `"24h"`, `"esta semana"`)
- `urgency_tag: str | None` — inline tag (e.g., `"Renovação ≤ 60 dias"`)
- `color_tier: Literal["blue", "amber", "gray"]`
- `automation_restriction: bool` — True → renders "contato humano apenas — sem automação" note

**`PanelData`**
- `record_count: int`
- `record_type: str` — e.g., `"leads ativos"`, `"contas"`, `"clientes"`
- `integration_target: str` — e.g., `"HubSpot"`, `"Klaviyo"`
- `model_date: str`
- `lgpd_note: str` — standardized compliance note
- `buttons: list[DownloadButton]` — max 4

**`DownloadButton`**
- `label: str` — e.g., `"Score file (.csv)"`
- `action: str` — download URL, file path, or CRM integration trigger
- `is_primary: bool` — first/leftmost button; blue fill style

### Contracts (`contracts/report-context.md`)

The `TaskContentMap` protocol is the contract every task must satisfy:

```python
class TaskContentMap(Protocol):
    task_id: ClassVar[str]
    icp: ClassVar[Literal["b2b_saas", "ecommerce"]]

    def build(self, case_id: str) -> ReportContext: ...
```

`build()` reads from `cases/{case_id}/` artifacts and returns a fully populated `ReportContext`. The `IcpAdapter` then transforms labels/values in-place before the context reaches the Jinja2 renderer.

The `IcpAdapter` contract:
- Input: `ReportContext` + `icp` literal
- Output: `ReportContext` with all ICP rules applied (monetary labels, unit-of-analysis text, segment names, automation restriction flags, subscription flags)
- Pure function — no side effects, no file I/O

---

## Complexity Tracking

No constitution violations requiring justification. Gate V action (adding report smoke test to gate4.py) is an extension of existing QA infrastructure, not a new principle.

---

<!-- SPECKIT START -->
Read the current plan: specs/008-output-template-design/plan.md
<!-- SPECKIT END -->
