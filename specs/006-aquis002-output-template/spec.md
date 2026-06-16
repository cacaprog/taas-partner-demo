# Feature Specification: AQUIS-002 Output Templates

**Feature Branch**: `006-aquis002-output-template`

**Created**: 2026-06-02

**Status**: Draft

---

## Overview

Create a set of standardized document and spreadsheet templates that analysts use when executing AQUIS-002 (Cohort Analysis por Canal de Aquisição) tasks. The templates cover both ICP variants — E-commerce with recurrence and B2B SaaS — and produce consistent, client-ready deliverables across all five output types defined in the task spec.

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 — Analyst generates Entregável 1: Cohort Curves (Priority: P1)

An analyst who has finished the cohort calculations opens the Entregável 1 template, pastes the computed data, and produces a client-ready PDF and XLSX showing revenue/retention curves per channel.

**Why this priority**: The cohort curves are the analytical core of AQUIS-002 and are referenced by all other deliverables. Without them, the remaining outputs cannot be validated.

**Independent Test**: Given a completed cohort dataset (at least 3 channels × 12 months), an analyst can open the XLSX template, fill in the data tables, export the PDF charts, and deliver both files to the client.

**Acceptance Scenarios**:

1. **Given** a computed cohort dataset with 3+ channels, **When** the analyst fills the XLSX data tables, **Then** the embedded charts update automatically to show revenue and retention curves per channel per month.
2. **Given** the XLSX is complete, **When** the analyst exports to PDF, **Then** the PDF contains one chart per channel with labeled axes, a legend, and a section header matching Entregável 1.
3. **Given** an E-commerce dataset, **When** the analyst uses the E-commerce variant, **Then** the template shows revenue acumulada (R$) curves. **Given** a B2B SaaS dataset, **When** using the SaaS variant, **Then** the template shows MRR retention curves.
4. **Given** a channel cohort with fewer than 3 months of data, **When** the analyst fills the table, **Then** the template flags that channel as "dados insuficientes" rather than rendering an incomplete chart.

---

### User Story 2 — Analyst generates Entregável 2: LTV & Payback Table (Priority: P1)

An analyst fills in the summary metrics table and produces the LTV/Payback comparison per channel, including benchmark comparisons.

**Why this priority**: The LTV × CAC table is the primary decision-support artifact and must be accurate before the budget matrix (Entregável 3) can be built.

**Independent Test**: Given calculated CAC, LTV-12m, LTV-24m, and payback values per channel, the analyst fills the summary table in the XLSX, and the PDF section auto-formats with conditional color coding against benchmarks.

**Acceptance Scenarios**:

1. **Given** CAC and LTV values per channel, **When** the analyst fills the summary table, **Then** the XLSX calculates LTV:CAC ratio automatically and applies green/yellow/red conditional formatting based on benchmark thresholds.
2. **Given** the E-commerce variant, **When** LTV:CAC ≥ 3:1, **Then** the cell is highlighted green; between 2:1–3:1 yellow; below 2:1 red.
3. **Given** the B2B SaaS variant, **When** the NRR column is present, **Then** NRR ≥ 110% is highlighted green; 100%–110% yellow; < 100% red.
4. **Given** a channel with insufficient data for payback calculation, **When** left blank, **Then** the cell displays "n/d" and the PDF note reads "Dados insuficientes para cálculo de payback."
5. **Given** the completed table, **When** exported to PDF, **Then** the benchmark reference box is included below the table with ICP-specific values.

---

### User Story 3 — Analyst generates Entregável 3: Budget Decision Matrix (Priority: P2)

An analyst uses the 2×2 quadrant template (LTV × CAC for E-commerce; NRR × CAC for SaaS) to classify channels and produce the budget allocation slide.

**Why this priority**: The matrix slide is the most used artifact in client handoff meetings; it must be self-explanatory without the analyst present.

**Independent Test**: Given LTV:CAC (or NRR:CAC) coordinates per channel, the analyst places channels on the quadrant template and exports a single-page PDF slide with channel labels and quadrant-based recommendations.

**Acceptance Scenarios**:

1. **Given** 3+ channels with LTV and CAC values, **When** the analyst enters the channel coordinates, **Then** each channel appears as a labeled data point in the correct quadrant.
2. **Given** a channel in the "Alto LTV, Baixo CAC" quadrant, **Then** the recommendation text reads "Escalar — maior retorno por real investido."
3. **Given** a channel in the "Baixo LTV, Alto CAC" quadrant, **Then** the recommendation text reads "Revisar ou pausar — baixo retorno relativo."
4. **Given** the E-commerce variant, **Then** the Y-axis label reads "LTV 12 meses (R$)"; given the SaaS variant, **Then** it reads "NRR 12 meses (%)."
5. **Given** the completed matrix, **When** exported to PDF, **Then** the output is exactly 1 page in A4 landscape format with all channel labels visible and not overlapping.

---

### User Story 4 — Analyst assembles Entregável 4: Executive Report (Priority: P2)

An analyst uses the executive report template to write the narrative report, embedding the outputs of Entregáveis 1–3 and adding context-specific commentary.

**Why this priority**: The executive report is the primary client deliverable — the artifact the client will share internally and reference when making budget decisions.

**Independent Test**: Given completed Entregáveis 1–3, an analyst can open the report template, fill in the narrative sections, insert the pre-built exhibits, and export a PDF of ≤ 15 pages.

**Acceptance Scenarios**:

1. **Given** the template is opened, **Then** it contains the following sections in order: Sumário Executivo, Metodologia, Curvas de Cohort (Entregável 1 exhibit), Análise de LTV e Payback (Entregável 2 exhibit), Matriz de Decisão (Entregável 3 exhibit), Recomendações, Limitações e Premissas, Declaração LGPD.
2. **Given** the analyst fills all mandatory fields, **When** exported to PDF, **Then** the output is ≤ 15 pages in A4 portrait.
3. **Given** an exception scenario was triggered (e.g., UTM coverage < 70%), **When** the analyst selects the corresponding exception flag, **Then** the Limitações section auto-populates the appropriate exception language from the spec.
4. **Given** the report is complete, **Then** no client PII (e-mail, nome, CPF) appears anywhere in the document.

---

### User Story 5 — Analyst prepares Entregável 5: Handoff Session Deck (Priority: P3)

An analyst uses the handoff presentation template to prepare the 75-minute session slides, structured per the Conectivo standard.

**Why this priority**: Valuable but can be prepared manually from the other deliverables; lower risk of quality variance than the data-heavy outputs.

**Independent Test**: An analyst can open the handoff deck template and, by copying outputs from Entregáveis 1–4, produce a complete 75-minute session presentation without creating any slides from scratch.

**Acceptance Scenarios**:

1. **Given** the handoff deck template is opened, **Then** it contains agenda slides for each phase: Abertura (10 min), Resultados — Cohort Curves (15 min), Resultados — LTV & Payback (15 min), Matriz de Decisão (10 min), Recomendações e Próximos Passos (20 min), Q&A (5 min).
2. **Given** the analyst fills in the client name and date fields, **Then** all slides update automatically via linked fields.
3. **Given** the deck is exported, **Then** the export is in PDF format and the speaker notes are preserved.

---

### Edge Cases

- What happens when a channel has fewer than 3 months of data? → Template flags as "dados insuficientes" and excludes from benchmark comparison.
- What happens when UTM coverage is below 70%? → Report template auto-populates the exception language from Protocol 9.1 of the task spec.
- What happens when LTV < CAC for all channels? → Entregável 2 template inserts the systemic retention warning from Protocol 9.2, recommending RETEN-001.
- What happens when the analyst uses the E-commerce variant for a SaaS client (or vice versa)? → Template header includes a visible ICP label; analyst must confirm ICP match before export.
- What happens when a channel is present in the E-commerce data but absent from the SaaS data (or vice versa)? → Each ICP variant has its own standalone template; they are not combined in a single file.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The template set MUST include two ICP variants for each deliverable type — one for E-commerce with recurrence and one for B2B SaaS.
- **FR-002**: The XLSX templates MUST auto-calculate derived metrics (LTV:CAC ratio, payback period in months) from raw inputs entered by the analyst.
- **FR-003**: The XLSX templates MUST apply ICP-specific conditional formatting to highlight metrics against the benchmark thresholds defined in AQUIS-002.
- **FR-004**: Each deliverable template MUST be exportable to PDF without requiring design tools beyond what is included in the template itself.
- **FR-005**: The executive report template (Entregável 4) MUST include a pre-written LGPD compliance declaration section.
- **FR-006**: The executive report template MUST include exception language snippets for Protocol 9.1 (UTM coverage < 70%) and Protocol 9.2 (LTV < CAC in all channels), selectable by the analyst.
- **FR-007**: The budget decision matrix template (Entregável 3) MUST use different axis labels per ICP variant: Y-axis "LTV 12 meses (R$)" for E-commerce; "NRR 12 meses (%)" for B2B SaaS.
- **FR-008**: The executive report template MUST enforce a maximum of 15 pages when exported to PDF; content that exceeds this limit MUST be clearly marked for the analyst.
- **FR-009**: Templates MUST NOT include any placeholder personal data (e-mail, nome, CPF) in any default section, example, or footer.
- **FR-010**: Each template file MUST display a visible ICP label (e.g., "E-commerce" or "B2B SaaS") in the header or cover page so the analyst cannot accidentally deliver the wrong variant.
- **FR-011**: The handoff presentation template (Entregável 5) MUST contain pre-built agenda slides with time allocations matching the 75-minute structure defined in the task spec.
- **FR-012**: All monetary values in templates MUST be formatted in BRL (R$) by default.

### Key Entities

- **Cohort**: A group of customers/accounts acquired in the same channel during the same calendar month. Key attributes: channel, entry month, size (n), revenue series (m1–m24).
- **Channel**: An acquisition source identified by UTM (E-commerce) or CRM origin field (SaaS). Key attributes: name, monthly investment, CAC.
- **Deliverable Template**: A file (XLSX, PDF, or presentation) structured to receive computed data from the analyst and produce a client-ready output. Key attributes: ICP variant, deliverable number, version.
- **Benchmark Reference**: ICP-specific threshold values embedded in templates for conditional formatting and report commentary. Not editable by the analyst in the template itself.
- **Exception Flag**: A selectable option in the report template that inserts pre-written protocol language when an exception condition applies (UTM coverage, LTV < CAC).

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An analyst with the completed cohort data can produce all five deliverables in under 4 hours of template-filling work per client engagement.
- **SC-002**: 100% of client deliverables produced using the templates pass the AQUIS-002 Acceptance Criteria checklist (§6 of the task spec) without manual additions.
- **SC-003**: Zero instances of personal data (PII) appearing in client-delivered PDFs generated from the templates.
- **SC-004**: Each PDF export produced from the templates is within the page limit specified in the task spec (Entregável 4: ≤ 15 pages; Entregável 3: exactly 1 page).
- **SC-005**: Benchmark thresholds shown in the templates match the values specified in AQUIS-002 §5 for both ICP variants, with zero discrepancies detectable by a peer reviewer.
- **SC-006**: An analyst unfamiliar with the templates can produce a correct Entregável 2 (LTV & Payback table) by following only the instructions embedded in the template itself, without consulting the task spec.

---

## Assumptions

- Analysts have access to standard productivity software capable of opening XLSX files and rendering PDF exports (e.g., Google Sheets + Google Docs, or Microsoft Excel + Word).
- The templates are used after the analytical computation is complete — they are output formatting tools, not computation engines. Complex statistical calculations (e.g., confidence intervals for LTV projections) are performed externally and pasted into the templates.
- Both ICP variants (E-commerce and B2B SaaS) are delivered as separate, standalone template files — not as tabs within a single shared file.
- Template versioning follows the same version numbering convention as the task spec (e.g., template v1.1.0 corresponds to task spec v1.1.0).
- The handoff presentation template (Entregável 5) is a slide deck format (e.g., Google Slides or PowerPoint); not a standalone PDF report.
- Benchmark reference values embedded in the templates are static and match AQUIS-002 v1.1.0; they are updated only when the task spec is updated.
- Mobile viewing of the templates is out of scope; templates are optimized for desktop use.
