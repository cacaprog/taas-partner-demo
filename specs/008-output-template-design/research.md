# Research: Universal Output Template — TaaS Catalog Reports

**Date**: 2026-06-02  
**Feature**: `008-output-template-design`

---

## Decision 1: PDF Export Backend

**Decision**: WeasyPrint (HTML → PDF via CSS Paged Media)

**Rationale**: The new 4-panel output template is a styled HTML/CSS document with colored left-border action rows, metric boxes, and flex-based layout. Pandoc + LaTeX (used by `diag001_pdf_utils.py` and `aquis002_pdf_utils.py`) requires Unicode sanitization and cannot faithfully reproduce CSS-based visual design — it works for text-heavy Markdown reports but not for designed component layouts. WeasyPrint renders HTML/CSS directly to PDF, preserving all box model properties, border colors, and spacing. It handles `@page` rules for margins and runs headlessly with no browser requirement.

**Alternatives considered**:
- **Pandoc + LaTeX**: Already in use for Markdown reports. Rejected for this feature — cannot render CSS border accents, flex layouts, or custom metric box components without extensive LaTeX customization.
- **Chromium headless (Puppeteer/Playwright)**: High fidelity but heavy dependency (full browser install). Rejected — overkill for a server-side Python pipeline; WeasyPrint achieves the same result at lower cost.
- **wkhtmltopdf**: Unmaintained (last release 2020). Rejected.

**Implementation note**: WeasyPrint must be added to project dependencies. The PDF variant of the report uses the same Jinja2 template as the HTML variant; static SVG bar charts are rendered server-side (see Decision 2).

---

## Decision 2: Chart Rendering for PDF Compatibility

**Decision**: Server-side SVG bar charts for PDF; Chart.js canvas for HTML interactive version

**Rationale**: Chart.js requires JavaScript execution in a browser context. WeasyPrint does not execute JavaScript. The Panel 02 predictor bars (top 3 signals) and their relative importance values are simple horizontal bar charts. These can be rendered as inline SVG directly in the Jinja2 template — no JS needed. The HTML-for-download version can optionally include Chart.js for interactivity, but the primary rendered output (the report, not the full case dashboard) uses static SVG.

**Alternatives considered**:
- **Render chart to base64 PNG server-side (matplotlib/plotly)**: Would work but adds a heavyweight dependency for simple bar charts. Rejected in favor of pure CSS/SVG in the Jinja2 macro.
- **Keep Chart.js only (HTML-only export)**: Rejected — the spec requires PDF export, and Panel 02 bar charts are part of the spec.

**Implementation note**: The `PredictorBar.relative_importance` value (0.0–1.0) maps directly to a CSS/SVG bar width percentage. The `components.html.j2` macro renders a `<svg>` bar chart inline. The same macro renders identically in HTML and PDF.

---

## Decision 3: IcpAdapter Contract

**Decision**: Content maps produce raw/canonical data; `IcpAdapter` transforms labels and values in-place before rendering

**Rationale**: Embedding ICP logic inside each content map would scatter 12 × 2 = 24 conditional branches throughout the codebase. A single `IcpAdapter` applies all ICP differentiation rules in one place, making the rules auditable and testable independently of the content maps.

**Contract**:
- Content maps produce `ReportContext` with canonical fields (e.g., `metric_label: "Receita mensal em risco"` for the MRR concept, regardless of ICP)
- `IcpAdapter.apply(context, icp)` rewrites: monetary labels (MRR → LTV/receita for E-commerce), unit-of-analysis text (conta → cliente), segment names (Mid-Market → Potential Loyalists when RFM applies), and sets `ActionRow.automation_restriction` for B2B SaaS Mid-Market/Enterprise rows
- The adapter is a pure function — it clones and returns a new context, never mutates in-place

**Alternatives considered**:
- **ICP-specific content map subclasses**: Rejected — doubles the number of content map modules and makes the ICP rules hard to audit.
- **Jinja2 `if icp == "b2b_saas"` conditionals in the template**: Rejected — the design spec's ICP rules are business logic, not presentation logic; they belong in Python, not in the template.

---

## Decision 4: Gate 4 Smoke Test Scope

**Decision**: Add `ReportGenerator.smoke_test(case_id, task_id)` method; Gate 4 validator calls it for all contracted tasks with status `ready`

**Rationale**: Constitution Principle V requires every critical quality check to be a deterministic assertion. A report that fails to render (Jinja2 error, missing context field, invalid action row count) must block client handoff. The smoke test is the minimum: render without exception AND HTML contains all four panel IDs.

**Smoke test assertions**:
1. `render()` completes without exception
2. Output HTML contains `id="panel-verdict"`, `id="panel-insights"`, `id="panel-actions"`, `id="panel-data"`
3. Panel 03 action row count ≤ 4
4. Panel 01 metric box count is 3 or 4

**Failure behavior**: Raises `OutputValidationError` with specific violation list; Gate 4 status is set to `FAILED`.

**Alternatives considered**:
- **Only check render-without-exception**: Rejected — too weak; a template could render with missing panels and still "succeed".
- **Full visual regression testing (screenshot diff)**: Out of scope for this feature; no baseline screenshots exist.
