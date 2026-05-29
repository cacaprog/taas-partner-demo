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

**Decision**: Chart.js v4 inlined as a single `<script>` tag (~200KB minified). Each chart is defined as a JSON dataset embedded in the HTML and rendered via `new Chart(ctx, config)` in the page's inline JS. The Python generator produces the JSON config objects; the Jinja2 template wires them to their `<canvas>` elements.

**Rationale**: The feature spec (§5.2) explicitly names Chart.js as the required library. Beyond the spec mandate, Chart.js is 15× smaller than Plotly (~200KB vs ~3MB), leaving ample budget within the 5MB file size constraint for embedded fonts and base64-encoded score files. The Python generator only needs to produce JSON config dicts — no chart rendering in Python — which simplifies the generator and eliminates the Plotly dependency.

**Alternatives considered**:
- Plotly (previously planned): ~3MB JS bundle alone; consumes 60% of the 5MB budget before any data is embedded. The spec explicitly chose Chart.js over Plotly for this reason.
- matplotlib → base64 PNG: static images, no hover/tooltip interactivity. Wrong for a client analytics dashboard.
- D3: smaller runtime but requires bespoke chart authoring for every chart type. Chart.js provides line, bar, doughnut, and scatter out of the box.
- External CDN reference: violates the "no internet required" constraint.

---

## Decision 4: CSS Design System

**Decision**: Dark-theme design system as specified in dashboard-spec.md §6. Custom hand-authored CSS with CSS custom properties. Fraunces (variable font) for KPI display numbers and Expan001 headings; DM Sans for all interface text. Both fonts inlined as base64 woff2 in a `<style>` block to satisfy the offline constraint.

**Rationale**: The spec defines the exact design system (§6.1–6.4) including the dark background (`#0c0c0c`), semantic color scale, and font pairing rationale. Fraunces creates immediate visual hierarchy for KPI values; DM Sans ensures legibility at small sizes. Hand-authored CSS avoids a build step and keeps the implementation aligned with the spec's 4px spacing system and specific border/radius tokens.

**Design tokens** (from dashboard-spec.md §6.2):
```css
/* Base */
--bg:           #0c0c0c;
--surface:      #131313;
--surface2:     #1a1a1a;
--border:       rgba(255,255,255,0.07);
--border-em:    rgba(255,255,255,0.15);
--ink:          #f0ede8;
--muted:        rgba(240,237,232,0.45);
--subtle:       rgba(240,237,232,0.20);

/* Semantic */
--success:      #7db87d;
--warning:      #d4a847;
--danger:       #e05252;
--info:         #6b9fd4;

/* Risk tiers */
--risk-critical: #e05252;
--risk-high:     #e09252;
--risk-medium:   #d4c45a;
--risk-low:      #7db87d;

/* Spacing (4px base) */
--space-1: 4px; --space-2: 8px; --space-3: 12px;
--space-4: 16px; --space-5: 20px; --space-6: 24px;
--space-8: 32px; --space-12: 48px;
```

**Alternatives considered**:
- Light theme (previously planned): The spec explicitly chose dark theme for the visual hierarchy benefit of Fraunces display numbers against dark backgrounds.
- System font stack: The spec's Fraunces/DM Sans pairing is a deliberate differentiation from the "Inter in everything" default; system fonts would undermine the visual identity.
- Tailwind CSS: requires a build step incompatible with the Python-only generator constraint.

---

## Decision 5: Data Input Contract — What the Generator Reads

**Decision**: The generator reads the following structured files:

| Source File | Used For | New? |
|-------------|----------|------|
| `tracker/cases.yaml` | Case metadata, task statuses, planned/actual dates | Existing |
| `cases/{id}/qa/gate1_report.json` | DIAG-001: sources assessed, readiness verdict, risk summary | Existing |
| `cases/{id}/qa/gate3_report.json` | Model performance metrics (AUC, precision, KS) | Existing |
| `cases/{id}/qa/gate4_report.json` | Output completeness status per deliverable | Existing |
| `cases/{id}/qa/metrics.json` | Model metrics for inline display | Existing |
| `cases/{id}/outputs/scorecard.json` | DIAG-001 scorecard for inline metrics | Existing |
| `cases/{id}/outputs/churn_scores.csv` | Score list table (RETEN-001) + download payload | Existing |
| `cases/{id}/outputs/channel_ranking.csv` | LTV by channel — summary row (AQUIS-002, Pet) | Existing |
| `cases/{id}/qa/model_card.md` | Algorithm, key features, model version | Existing |
| `cases/{id}/outputs/churn_history.parquet` | 12-week trend series for churn rate + MRR at risk | **New** |
| `cases/{id}/outputs/winback_segments.csv` | Win-back pipeline segments (RETEN-001) | **New** |
| `cases/{id}/outputs/cohort_by_channel.parquet` | LTV D30/D90/D180/D365 per channel + retention curve (AQUIS-002) | **New** |
| `cases/{id}/outputs/dashboard_meta.json` | Data freshness metadata (source dates, next run, score coverage) | **New** |

The new files (`churn_history`, `winback_segments`, `cohort_by_channel`, `dashboard_meta`) must be produced by the RETEN-001 and AQUIS-002 pipeline steps before the dashboard generator runs.

**Rationale**: The generator is a consumer of the existing pipeline, not a new producer. The four new files correspond directly to the new modules in the updated spec (12-week trend, win-back pipeline, retention curve, freshness indicator) and must be produced by the task pipeline steps, not by the generator itself.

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
