# Research: Client Case Dashboard

**Feature**: 003-client-case-dashboard | **Date**: 2026-05-29

---

## Decision 1: Dashboard Delivery Format

**Decision**: Single self-contained HTML file with all assets inline (Plotly offline mode, embedded CSS, no external fonts or CDN).

**Rationale**: The spec requires the dashboard to open in-browser without a server, login, or internet connection. Google Drive link sharing distributes a single file. Self-contained HTML is the only format that satisfies all three constraints simultaneously.

**Alternatives considered**:
- Looker Studio (already used for some task dashboards): requires Google account, internet, and manual data sync — violates the "no login" constraint for the handoff deliverable.
- PDF export: loses interactivity (hover tooltips, collapsible sections) and produces a larger file.
- Separate HTML + assets ZIP: adds client friction (unzip step, relative path issues) with no benefit over a single file.

---

## Decision 2: Templating Engine

**Decision**: Jinja2 for HTML generation.

**Rationale**: Jinja2 is already available in the Python ecosystem, supports conditional blocks (`{% if task in contracted_tasks %}`), template inheritance (`{% extends %}`), and macro reuse for repeated patterns (insight metric cards, status badges). It produces clean, readable HTML without requiring a JS build step.

**Alternatives considered**:
- String interpolation (f-strings): unmanageable at dashboard scale; no conditional rendering.
- React/Next.js → static export: introduces a Node.js dependency and build pipeline. Violates the constitution's approved stack (Python-centric) and the "no build step" constraint.
- Mako: viable but less ecosystem support than Jinja2; no compelling advantage.

---

## Decision 3: Chart Embedding Strategy

**Decision**: Plotly charts rendered in Python and embedded as self-contained HTML divs using `plotly.io.to_html(full_html=False, include_plotlyjs='cdn')` — but with the Plotly JS bundle inlined at the top of the page once using `include_plotlyjs=True` on the first chart and `False` on subsequent charts.

**Rationale**: Plotly is already in the constitution stack. Its `to_html` method supports fully offline embedding. A single Plotly JS bundle (~3MB minified) is included once; all charts after that are pure JSON + a `<div>` reference. This keeps the total file size predictable and under the 5MB spec constraint.

**Alternatives considered**:
- matplotlib → base64 PNG: static images, no hover/tooltip interactivity. Acceptable for PDFs; wrong for a client dashboard.
- Vega-Lite / D3: lighter runtime, but requires new dependency and authoring paradigm. No compelling advantage over already-approved Plotly.
- External CDN reference: violates the "no internet required" constraint.

---

## Decision 4: CSS Design System

**Decision**: A single embedded `main.css` with a minimal design system: 2 accent colors (Conectivo brand), system font stack (no Google Fonts), 8-point spacing grid, and a card-based layout for sections.

**Rationale**: External font loading would break the offline constraint. System fonts (e.g., `-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto`) render well cross-platform. The 8-point grid ensures visual consistency without a CSS framework. Keeping it hand-authored (not Tailwind/Bootstrap) avoids a build step and a potentially large CSS bundle.

**Design tokens** (established for implementation):
```
--color-background:   #FAFAFA
--color-surface:      #FFFFFF
--color-border:       #E5E7EB
--color-accent:       #0F4C81   (Conectivo primary — navy)
--color-accent-light: #EBF2FB
--color-text-primary: #111827
--color-text-muted:   #6B7280
--color-success:      #16A34A
--color-warning:      #D97706
--color-danger:       #DC2626
--color-pending:      #9CA3AF
--space-base:         8px
--radius-card:        8px
--font-stack:         -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif
```

**Alternatives considered**:
- Bootstrap: large file (~30KB CSS min), opinionated component classes that fight custom design. Overkill for a single-page static dashboard.
- Tailwind CSS: requires a build step (PurgeCSS) to produce a minimal bundle. Incompatible with Jinja2 template composition without extra tooling.

---

## Decision 5: Data Input Contract — What the Generator Reads

**Decision**: The generator reads the following structured files (all already produced by the existing pipeline):

| Source File | Used For |
|-------------|----------|
| `tracker/cases.yaml` | Case metadata, task statuses, planned/actual dates |
| `cases/{case_id}/qa/gate1_report.json` | DIAG-001 insights: sources assessed, readiness verdict, risk summary |
| `cases/{case_id}/qa/gate3_report.json` | Model performance metrics (AUC, precision, KS) |
| `cases/{case_id}/qa/gate4_report.json` | Output completeness status per deliverable |
| `cases/{case_id}/qa/metrics.json` | Model metrics for inline display |
| `cases/{case_id}/outputs/scorecard.json` | DIAG-001 scorecard for inline metrics |
| `cases/{case_id}/outputs/churn_scores.csv` | Risk segment distribution (RETEN-001) |
| `cases/{case_id}/outputs/channel_ranking.csv` | LTV by channel (AQUIS-002, Pet) |
| `cases/{case_id}/outputs/churn_scores.csv` (SaaS columns) | Account-level risk for SaaS RETEN |

**Rationale**: The generator is a consumer of the existing pipeline, not a new producer. Reading from already-defined QA artifacts ensures case isolation (each file is namespaced by case directory) and enforces the gate dependency (Gate 4 report must exist and pass before the generator runs).

**Alternatives considered**:
- Passing all metrics as CLI arguments: brittle, not self-documenting, hard to audit.
- Generating a separate `dashboard_data.json` intermediate file: adds a step without reducing coupling.

---

## Decision 6: Task Set Conditional Logic

**Decision**: The generator receives a `contracted_tasks` list (read from `tracker/cases.yaml`) and passes it to the Jinja2 context. Templates use `{% if 'AQUIS-002' in contracted_tasks %}` guards to include/exclude sections.

**Task sets by case**:
```python
TASK_SETS = {
    "dp-pet-001":  ["DIAG-001", "RETEN-001", "AQUIS-002"],
    "dp-moda-001": ["DIAG-001", "RETEN-001", "EXPAN-001"],
    "dp-saas-001": ["DIAG-001", "AQUIS-001", "RETEN-001"],
}
```

**Rationale**: Hard-coding task sets in the generator would require code changes for new cases. Reading from `cases.yaml` keeps the generator data-driven and reusable.

---

## Decision 7: Score File Download Mechanism

**Decision**: The score CSV is embedded as a base64-encoded `data:` URI in a hidden `<a>` tag. Clicking the download button triggers a JavaScript `click()` on that anchor. This works without a server and produces a correctly named file (`churn_scores_{case_id}_{score_date}.csv`).

**Rationale**: The alternative (linking to a relative file path) only works if the dashboard HTML and the CSV are in the same directory and served from a server — which violates the "single file, no server" constraint.

**File size consideration**: The score file for ~5,000 customers is approximately 200–400KB as CSV, which becomes ~270–540KB as base64. Well within the 5MB total budget.
