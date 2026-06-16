# Feature Specification: Universal Output Template — TaaS Catalog Reports

**Feature Branch**: `008-output-template-design`

**Created**: 2026-06-02

**Status**: Draft

**Input**: User description: "based on @docs/superpowers/specs/2026-06-02-output-template-design.md"

---

## Overview

Design and implement the universal output template that renders every client-facing task report in the TaaS catalog. All 12 tasks share the same 4-panel shell and visual system; only the content inside each panel varies by task and ICP. The template must support two reading speeds — an executive scan (under 30 seconds) and an operational deep-dive — in a single view.

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 — Executive reads the Verdict at a glance (Priority: P1)

A C-level or VP opens a task report and understands the business situation — what is happening and what it means for the company — in under 30 seconds, without scrolling or reading body text.

**Why this priority**: The Verdict panel is the first thing the client sees and the reason they act. If Panel 01 does not deliver a clear, quantified business finding instantly, the entire report fails its primary purpose.

**Independent Test**: Open any report for any task and ICP. Within 30 seconds, a reader with no prior context must be able to state: (a) what the main finding is, (b) one number that quantifies it, and (c) what is at stake.

**Acceptance Scenarios**:

1. **Given** a rendered AQUIS-001 report for a B2B SaaS client, **When** the executive opens it, **Then** Panel 01 shows a bold headline stating the number of hot leads and the team's current mismatch, plus exactly 3–4 metric boxes (hot lead count, MRR potential, recommended SLA, suppression %).
2. **Given** a rendered RETEN-001 report for a B2B SaaS client, **When** the executive opens it, **Then** Panel 01 headline quantifies MRR at risk and how many accounts need action this week, and metric boxes show no more than 4 values.
3. **Given** any report where a headline would describe methodology rather than business consequence, **When** it is rendered, **Then** that headline is rejected — the template enforces the formula `[Quantified finding]. [Implied urgency or consequence].`

---

### User Story 2 — Operational manager reads Insights and takes action (Priority: P2)

A CS manager, SDR lead, or e-commerce operations manager opens the same report and uses Panels 02 and 03 to understand what the data reveals and exactly what to do — who does what, by when.

**Why this priority**: The operational layer is the report's primary consumer for execution. Panels 02 and 03 must convert findings into unambiguous instructions with owners and deadlines.

**Independent Test**: Open any report. The operational reader must be able to identify: (a) the business gap in Block A without knowing how the model works, (b) the supporting evidence in Block B, (c) every action row's responsible role, action, and deadline.

**Acceptance Scenarios**:

1. **Given** a rendered RETEN-001 report, **When** the CS manager reads Panel 03, **Then** each action row shows a tier label with account count, a role + action + deadline, and renewal urgency tags where `days_until_renewal` is critical.
2. **Given** a rendered AQUIS-001 report, **When** the SDR lead reads Panel 02, **Then** Block A describes the gap between current MQL criteria and what the data shows (in plain language), and Block B shows the top 3 conversion predictors as a bar chart plus model performance metrics.
3. **Given** any action row in Panel 03, **When** it is rendered, **Then** it always contains a responsible role, a specific action, and a deadline — never just a description with no owner or no timeline.

---

### User Story 3 — Client navigates between tasks predictably (Priority: P3)

A client who has contracted multiple TaaS tasks (e.g., DIAG-001 + AQUIS-001 + RETEN-001) opens different reports over time and always knows where to find the business finding, the evidence, the actions, and the data download — regardless of which task they are reading.

**Why this priority**: Consistent navigation reduces cognitive load and builds trust. If the layout changes between tasks, clients lose orientation and confidence.

**Independent Test**: Switch between any two different task reports for the same client. The panel positions, labels, and section order must be identical. Only the content inside panels differs.

**Acceptance Scenarios**:

1. **Given** a client has access to both a DIAG-001 and an AQUIS-001 report, **When** they navigate between them, **Then** the panel sequence (Header → 01 Verdict → 02 Insights → 03 Actions → 04 Data) is identical in both.
2. **Given** any two reports for the same client, **When** viewed side by side, **Then** panel labels (`01 · Verdict`, `02 · Insights`, `03 · Actions`, `04 · Data`) are in the same position and use the same visual weight.
3. **Given** a client reads Panel 04 on any report, **When** they want to download the primary operational file, **Then** it is always the leftmost button with a blue filled style.

---

### User Story 4 — ICP-appropriate language and metrics are applied automatically (Priority: P4)

A B2B SaaS client and an E-commerce client receive the same task (e.g., AQUIS-001) but see reports tailored to their business model — account-level language and MRR metrics for B2B SaaS, customer-level language and LTV/receita metrics for E-commerce.

**Why this priority**: Mismatched language (e.g., "MRR" in an e-commerce report) undermines credibility and creates confusion. ICP differentiation is non-negotiable for client trust.

**Independent Test**: Generate the same task report for a B2B SaaS ICP and an E-commerce ICP. Every monetary metric, unit of analysis label, segment name, and integration target must differ according to the ICP rules.

**Acceptance Scenarios**:

1. **Given** a B2B SaaS EXPAN-001 report, **When** rendered, **Then** all monetary values are in MRR, the unit of analysis is "conta", segment labels are SMB / Mid-Market / Enterprise, and Mid-Market/Enterprise action rows include "contato humano apenas — sem automação".
2. **Given** an E-commerce EXPAN-001 report, **When** rendered, **Then** monetary values use LTV or receita (never MRR), the unit of analysis is "cliente", RFM segment names are spelled out (Champions, At Risk, etc.), and the `is_subscriber` flag is called out in Panel 03 when relevant.
3. **Given** a B2B SaaS report for RETEN-001 or EXPAN-001, **When** rendered, **Then** NRR and GRR are always present as reference metrics in Panel 02.

---

### User Story 5 — Client self-serves the operational output from Panel 04 (Priority: P5)

An operations analyst opens the report's Data panel and downloads the file they need — scored list, cohort curves, experiment backlog — without contacting Conectivo support.

**Why this priority**: Panel 04 closes the loop between insight and execution. If the download path is unclear or the wrong file appears first, the report creates work instead of removing it.

**Independent Test**: Open Panel 04 for any task report. Identify the primary file type for that task category and confirm it is the leftmost/primary button. Confirm that no more than 4 buttons are shown.

**Acceptance Scenarios**:

1. **Given** an AQUIS-001 report (ML model category), **When** the client opens Panel 04, **Then** the primary button is "Score file (.csv)", and CRM integration is available as a secondary action.
2. **Given** a DIAG-001 report (diagnostic category), **When** the client opens Panel 04, **Then** the primary button is "Relatório (.pdf)", and the panel metadata shows record count, data type, and model date.
3. **Given** any Panel 04, **When** a task has more than 4 deliverables, **Then** secondary files are grouped under a "Ver todos os entregáveis" link rather than adding a fifth button.
4. **Given** any Panel 04, **When** rendered, **Then** a LGPD compliance note is always present in the metadata line.

---

### Edge Cases

- What happens when a metric value is unavailable or suppressed (e.g., MRR projections blocked by Protocolo 9.1)? The metric box must show a suppressed state in gray, not a placeholder or zero.
- What happens when a task has fewer than 3 action tiers? Panel 03 shows only the tiers that apply — no empty rows.
- What happens when a B2B SaaS task has no `days_until_renewal` data? The renewal urgency tag is omitted entirely from Panel 03 rows.
- What happens when an E-commerce client has no subscriber data? The `is_subscriber` flag is omitted from Panel 03 without affecting other rows.
- What happens when a headline exceeds 2 lines at the rendered font size? The template must enforce a character limit or wrapping constraint so the headline never pushes metric boxes below the fold.

---

## Requirements *(mandatory)*

### Functional Requirements

**Universal Shell**

- **FR-001**: Every task report MUST render exactly 4 panels in fixed order: Header, 01 Verdict, 02 Insights, 03 Actions, 04 Data.
- **FR-002**: The panel sequence, panel labels, and header format MUST be identical across all 12 tasks and both ICPs.
- **FR-003**: The Header MUST display: client legal or commercial name, task ID + title (e.g., `AQUIS-001 · Lead Scoring`), ICP badge in pill format, and model date in `Modelo atualizado YYYY-MM-DD` format.
- **FR-004**: The ICP badge MUST use blue tint for B2B SaaS and green tint for E-commerce, always in pill format.

**Panel 01 — Verdict**

- **FR-005**: Panel 01 MUST contain exactly one headline (max 2 lines) that answers "what does this mean for my business right now?" using the formula `[Quantified finding]. [Implied urgency or consequence].`
- **FR-006**: Panel 01 MUST contain 3–4 metric boxes and NEVER more than 4. Each box has a short label (≤ 4 words) and a single value.
- **FR-007**: Metric boxes MUST NOT contain sub-labels or secondary values inside the box. Values requiring context belong in Panel 02.

**Panel 02 — Insights**

- **FR-008**: Panel 02 MUST open with Block A (business gap) before Block B (analytical evidence), separated by a horizontal divider.
- **FR-009**: Block A MUST be readable with zero knowledge of the underlying model — business language only, no model terminology.
- **FR-010**: Block B MAY include bar charts (top predictors/signals, max 3 items), model performance metrics, and benchmarks.
- **FR-011**: For B2B SaaS RETEN-001 and EXPAN-001 reports, Block B MUST include NRR and GRR as reference metrics.
- **FR-012**: For E-commerce reports where purchase cycle is relevant, Block B MUST include a vertical calibration note (e.g., "ciclo calibrado para beleza: 30–45 dias").

**Panel 03 — Actions**

- **FR-013**: Panel 03 MUST present stacked action rows, maximum 4 rows. Each row MUST contain: tier/segment label + count, role + action + deadline, and an optional inline urgency tag.
- **FR-014**: Action rows MUST use exactly two accent colors — blue (primary/urgent tier) and amber (secondary/time-bound tier) — plus gray for suppressed/no-action rows. No additional colors are permitted.
- **FR-015**: For B2B SaaS reports where `days_until_renewal` is critical, Panel 03 MUST include an inline `Renovação ≤ X dias` tag on the relevant action rows.
- **FR-016**: For B2B SaaS Mid-Market and Enterprise accounts, Panel 03 MUST note "contato humano apenas — sem automação".
- **FR-017**: For E-commerce reports where subscriber status is relevant, Panel 03 MUST call out the `is_subscriber` flag on the relevant rows.

**Panel 04 — Data**

- **FR-018**: Panel 04 MUST display one metadata line containing: record count, record type, integration target, and model date.
- **FR-019**: Panel 04 MUST display a LGPD compliance note in the metadata line on every report.
- **FR-020**: Panel 04 MUST show download/action buttons following the task-category rules: ML models get Score file + Report + CRM integration; Diagnostic/analysis tasks get Report + Data sheet + Executive slides; IA systems get Operational dashboard + Playbook + Technical docs; Framework tasks get Backlog + Protocol + Kickoff session.
- **FR-021**: The primary button (leftmost, blue fill) MUST always be the file the operational team acts on first. Maximum 4 buttons — overflow deliverables MUST be grouped under "Ver todos os entregáveis".

**Visual System**

- **FR-022**: The template MUST use only the defined color palette (surface, page-bg, border, border-subtle, text-primary, text-secondary, text-muted, text-label, accent-blue, accent-blue-bg, accent-amber, accent-amber-bg, bar-fill). No additional colors.
- **FR-023**: The template MUST use the system font stack (`-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif`) with defined size/weight rules per element type.
- **FR-024**: Panel padding, metric box padding, metric box gap, action row gap, and insight divider margin MUST match the spacing specification exactly.

**ICP Differentiation**

- **FR-025**: B2B SaaS reports MUST use "conta" (never "cliente" or "usuário") as the unit of analysis throughout all panels.
- **FR-026**: B2B SaaS reports MUST express all monetary values as MRR. E-commerce reports MUST use LTV or receita — never MRR.
- **FR-027**: E-commerce reports MUST spell out all RFM segment names in full (Champions, Loyal Customers, At Risk, Hibernating, Lost).
- **FR-028**: B2B SaaS segment labels MUST use: SMB, Mid-Market, Enterprise — always spelled out.

### Key Entities

- **Report**: A rendered output for one client, one task, and one ICP. Contains exactly 4 panels. Attributes: client name, task ID, ICP, model date, panel content.
- **Panel**: A fixed section within the report shell. Panels are numbered 01–04. Each panel has a label, a purpose, and task-specific content rules.
- **Metric Box**: A single-value display unit within Panel 01. Attributes: label (≤ 4 words), value (single number or formatted string), optional color accent.
- **Action Row**: A single instruction row within Panel 03. Attributes: tier label, segment count, role, action, deadline, optional urgency tag, color tier (blue / amber / gray).
- **ICP Badge**: A pill-format identifier on the Header. Values: "B2B SaaS" (blue tint) or "E-commerce" (green tint).
- **Task Content Map**: The specification of what content goes in each panel for each of the 12 tasks. Defined per task, applied per ICP variant.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An executive unfamiliar with the task reads Panel 01 and can state the main business finding and one quantified consequence in under 30 seconds for any of the 12 task types.
- **SC-002**: An operations manager reads Panels 02 and 03 and can identify the responsible role, required action, and deadline for each action row without additional context — for 100% of action rows across all task types.
- **SC-003**: A client switching between any two different task reports experiences zero layout disorientation — panel positions, labels, and section order are identical across all 12 tasks.
- **SC-004**: A B2B SaaS report and an E-commerce report for the same task share zero ICP-specific language leakage — no MRR in E-commerce output, no LTV language in B2B SaaS output, correct unit of analysis in all panels.
- **SC-005**: Panel 04 download flow is self-service — clients locate and initiate the primary file download without support intervention, for all task categories.
- **SC-006**: No report contains more than 2 accent colors in Panel 03 action rows (blue for primary, amber for secondary), and no fourth color is introduced across any of the 12 task reports.
- **SC-007**: All 12 task content maps render correctly — the correct metrics, predictors, segment labels, and download buttons appear for each task without manual override.

---

## Assumptions

- The output template is a client-facing HTML/CSS rendering layer — it consumes structured data produced by the pipeline and formats it for display; it does not generate the data itself.
- The dashboard is a single-page view per report; there is no multi-page pagination within a single task report.
- The template is rendered at desktop resolution for the primary use case; mobile responsiveness is out of scope for v1.
- Portuguese (Brazilian) is the sole language of the client-facing output; no multilingual support is required.
- The visual system (typography, colors, spacing) defined in the design spec is fixed — no client-level theme customization is required in v1.
- All 12 task types listed in the design spec are in scope; no additional task types are added in this feature.
- PDF export of the rendered report is a deliverable for some tasks (as defined in Panel 04 button rules); the PDF must faithfully reproduce the HTML rendering.
- The pipeline already produces structured output data conforming to each task's data model; the template consumes that data as input without modifying it.
- LGPD compliance note text is standardized across all reports; the specific wording is defined by the compliance team and passed as a constant.
