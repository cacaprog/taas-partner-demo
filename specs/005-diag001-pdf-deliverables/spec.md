# Feature Specification: DIAG-001 PDF Deliverables Generator

**Feature Branch**: `005-diag001-pdf-deliverables`

**Created**: 2026-06-02

**Status**: Draft

**Input**: Based on DIAG-001 Output Specification (§5) — applicable to both E-commerce and B2B SaaS ICP variants.

---

## Context

DIAG-001 (Data Readiness Audit) is the entry-point task of the Conectivo TaaS catalog. Upon completing the diagnostic work, the analyst must produce five formal deliverables for the client. This specification describes the system that generates these deliverables as structured PDF documents (and companion files where required), populated from structured data collected during the audit.

The two active ICP variants are:
- **E-commerce com recorrência** (DIAG-001_Ecomm): focus on guest checkout rate, ESP integration, clube/assinatura data, UTM coverage, and GA4 enhanced e-commerce.
- **B2B SaaS** (DIAG-001_B2B-SaaS): focus on CRM data quality, product usage signals, MRR synchronization, and contract history.

Both variants share the same five-deliverable output structure. ICP-specific content (risk signals, data source list, viability criteria) is injected per variant.

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 — Generate Data Inventory Report (Priority: P1)

An analyst who completed the data collection phase fills in a structured audit form and generates Entregável 1: a Data Inventory Report PDF of up to 15 pages. The report maps all declared data sources with their schema coverage, update frequency, and estimated volume.

**Why this priority**: This is the foundation deliverable — every other deliverable references the inventory. Without it the audit cannot be formally delivered.

**Independent Test**: Given a completed data source form for at least one ICP (E-commerce or B2B SaaS), the analyst can generate the PDF and verify it contains all declared sources, field completeness rates, and a source overlap/gap summary.

**Acceptance Scenarios**:

1. **Given** the analyst has completed the data source intake form, **When** they request generation of Entregável 1, **Then** the system produces a PDF of at most 15 pages containing: source map table, available fields by source with fill rate, and a gap/overlap summary.
2. **Given** the generated PDF, **When** any declared source is absent from the intake form, **Then** that source does not appear in the report.
3. **Given** the ICP is E-commerce, **When** the report is generated, **Then** it includes guest-checkout rate and ESP integration status as prominent fields in the source map.
4. **Given** the ICP is B2B SaaS, **When** the report is generated, **Then** it includes CRM account/contact structure and product usage tool coverage as prominent fields.

---

### User Story 2 — Generate Data Quality Scorecard (Priority: P1)

An analyst scores each of five data quality dimensions (Completude, Consistência, Temporalidade, Granularidade, Conformidade LGPD) on a 0–10 scale with written justification, and the system produces Entregável 2: a Data Quality Scorecard as both a formatted PDF section and a companion XLSX file.

**Why this priority**: The scorecard is the primary decision artifact — the client uses it to understand which analytic tasks are viable. It is required for Entregável 3 (Viability Assessment).

**Independent Test**: Given scores and justifications for all five dimensions, the analyst generates the PDF/XLSX pair and verifies the composite score is computed correctly and all justifications appear in the output.

**Acceptance Scenarios**:

1. **Given** scores and justifications entered for all five dimensions, **When** generation is triggered, **Then** the system outputs a PDF with a formatted scorecard table and an XLSX file with raw scores per dimension.
2. **Given** any dimension lacks a written justification, **When** generation is attempted, **Then** the system blocks generation and surfaces which dimensions are missing justifications.
3. **Given** custom dimension weights are specified, **When** the composite score is computed, **Then** the composite reflects the weighted average of the five dimension scores.
4. **Given** the generated XLSX, **When** opened by the client, **Then** raw dimension scores are readable without specialized software — standard spreadsheet tools suffice.

---

### User Story 3 — Generate Viability Assessment (Priority: P1)

An analyst maps the client's objective to relevant catalog tasks and rates each task's viability (🟢 Viável / 🟡 Condicional / 🔴 Inviável agora) with pre-conditions and remediation effort. The system embeds this as Entregável 3 within the main PDF.

**Why this priority**: The viability matrix is the commercial output of the audit — it defines which tasks the client can contract next, making it the primary conversion driver.

**Independent Test**: Given a declared client objective and viability ratings for at least three catalog tasks, the analyst generates the viability section and verifies it renders the complete matrix with pre-conditions and estimated remediation effort.

**Acceptance Scenarios**:

1. **Given** viability ratings for at least three catalog tasks relevant to the client's declared objective, **When** the section is generated, **Then** it renders a matrix table with task name, viability status (emoji + label), unmet pre-conditions, and remediation effort estimate.
2. **Given** the ICP is E-commerce, **When** guest checkout > 40% is flagged, **Then** RETEN-001 and EXPAN-001 are marked 🟡 or 🔴 with the guest-checkout rate cited as the blocking pre-condition.
3. **Given** the ICP is B2B SaaS, **When** CRM product usage data is absent, **Then** RETEN-001 is marked 🟡 or 🔴 with reduced predictive power noted as the limitation.
4. **Given** all tasks are rated 🔴, **When** the section is generated, **Then** a "Consultoria de Estruturação de Dados" recommendation is included as the recommended next step.

---

### User Story 4 — Generate Gap Analysis & Remediation Roadmap (Priority: P2)

An analyst documents identified data gaps with root cause, remediation options, effort estimates, and dependencies. The system produces Entregável 4 as a PDF section plus a 5-slide PowerPoint/Google Slides deck with a visual 90-day roadmap.

**Why this priority**: The roadmap gives the client a concrete action plan, increasing trust and likelihood of contracting the next task. It extends Entregável 3 with actionable next steps.

**Independent Test**: Given a list of at least two gaps with complete metadata (root cause, remediation option, effort estimate, dependency), the analyst generates the PDF section and slide deck and verifies the visual roadmap reflects the correct sequence and timing.

**Acceptance Scenarios**:

1. **Given** a list of documented gaps with root cause and effort estimates, **When** generation is triggered, **Then** the PDF section includes each gap with: priority ranking, root cause, internal vs. third-party remediation options, effort estimate (days/weeks), and upstream/downstream dependencies.
2. **Given** the gaps are documented, **When** the slide deck is generated, **Then** it contains exactly five slides covering: executive summary, gap list, remediation options, visual 90-day roadmap, and recommended next task.
3. **Given** the 90-day roadmap slide, **When** gaps have interdependencies, **Then** dependent gaps are sequenced after their prerequisites in the visual timeline.
4. **Given** the slide deck, **When** exported, **Then** it is available in both PowerPoint (.pptx) and Google Slides-compatible format.

---

### User Story 5 — Schedule and Document Handoff Session (Priority: P2)

An analyst schedules the 75-minute Entregável 5 handoff session, records the agenda structure, and the system generates a session brief document. After the session, a recording link is stored against the engagement record.

**Why this priority**: Formal handoff is required for the acceptance criteria — without it, the client cannot sign the Termo de Aceite. It is sequenced after deliverables 1–4 are complete.

**Independent Test**: Given confirmed deliverables 1–4 and a scheduled session time, the analyst generates the session brief and verifies the 75-minute agenda (20+20+20+15 min blocks) is correctly structured.

**Acceptance Scenarios**:

1. **Given** deliverables 1–4 are marked complete, **When** the session brief is generated, **Then** it contains the four-block agenda: Scorecard walkthrough (20 min), Viability Assessment discussion (20 min), Remediation Roadmap presentation (20 min), Q&A and next steps (15 min).
2. **Given** the session is completed, **When** the analyst records the session link, **Then** the system timestamps the recording and flags the 24-hour delivery deadline.
3. **Given** the 24-hour window has elapsed without a recording link, **Then** the system surfaces an overdue alert on the engagement record.

---

### Edge Cases

- What happens when the client's declared ICP does not match either E-commerce or B2B SaaS variant? → The analyst selects the closest variant and documents the deviation in the Assumptions section of the report.
- What happens when fewer than three catalog tasks are relevant to the client's objective? → The system allows the viability matrix with fewer rows but flags a warning that minimum coverage (three tasks) was not met.
- What happens when the intake form data is provided in a format other than the accepted input types (CSV, XLSX, Parquet)? → The system rejects unsupported formats and lists accepted formats for the analyst.
- How does the system handle guest checkout rate that is exactly 40%? → The threshold is exclusive: > 40% triggers the risk signal; exactly 40% does not.
- What happens if LGPD conformance dimension reveals personal identifiable data in the supplied extracts? → Generation of deliverables is blocked; the system notifies the analyst and provides a checklist for data anonymization before re-submission.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST support two ICP variants (E-commerce and B2B SaaS), injecting variant-specific data source fields, healthy-data signals, and risk signals into the appropriate deliverable sections.
- **FR-002**: The system MUST generate Entregável 1 (Data Inventory Report) as a PDF of at most 15 pages, containing a source map table, field availability by source (with fill rate), and a gap/overlap summary.
- **FR-003**: The system MUST generate Entregável 2 (Data Quality Scorecard) as both a formatted PDF section and a companion XLSX file; it MUST compute the weighted composite score from five dimension scores (Completude, Consistência, Temporalidade, Granularidade, Conformidade LGPD).
- **FR-004**: The system MUST block Entregável 2 generation when any of the five dimension justifications is empty.
- **FR-005**: The system MUST generate Entregável 3 (Viability Assessment) as an embedded section within the main PDF, rendering a matrix of at least three catalog tasks with viability status, unmet pre-conditions, and remediation effort estimate.
- **FR-006**: The system MUST apply ICP-specific viability rules automatically: for E-commerce, guest checkout > 40% sets RETEN-001 and EXPAN-001 to 🟡/🔴; for B2B SaaS, absent product usage data sets RETEN-001 to 🟡/🔴.
- **FR-007**: The system MUST generate Entregável 4 (Gap Analysis & Remediation Roadmap) as a PDF section and a five-slide deck in both .pptx and Google Slides-compatible format, including a visual 90-day roadmap that sequences gaps in dependency order.
- **FR-008**: The system MUST generate a session brief for Entregável 5 containing the four-block 75-minute agenda.
- **FR-009**: The system MUST track the 24-hour recording delivery deadline after the handoff session date and surface an overdue alert if the recording link is not recorded.
- **FR-010**: All generated PDF deliverables MUST be produced entirely in Brazilian Portuguese.
- **FR-011**: No personally identifiable data (CPF, full name, email address, phone number) MUST appear in any deliverable; the system MUST validate this before finalizing generation.
- **FR-012**: The system MUST allow the analyst to compile all deliverables into a single master PDF and into a named folder structure suitable for Google Drive sharing.

### Key Entities

- **Engagement**: Represents one DIAG-001 engagement. Attributes: ICP variant, client name (anonymized reference), declared business objective, creation date, status (draft / in progress / delivered / accepted).
- **DataSource**: One declared data source within an engagement. Attributes: source name, system type, data format, estimated volume, update frequency, available fields with fill rates.
- **QualityDimension**: One of the five scored dimensions. Attributes: dimension name, score (0–10), weight, written justification, analyst comments.
- **ViabilityEntry**: One catalog task evaluated in the viability matrix. Attributes: task ID (e.g., RETEN-001), viability status (green/yellow/red), unmet pre-conditions, remediation effort estimate, blocking risk signals.
- **DataGap**: One identified gap in the remediation roadmap. Attributes: priority rank, root cause, internal remediation option, third-party remediation option, effort estimate, upstream/downstream dependencies.
- **HandoffSession**: The scheduled Entregável 5 session. Attributes: scheduled date/time, attendee confirmation (decisor present), recording link, recording delivery deadline.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An analyst can produce all five deliverables for a single engagement within one working day of completing the data intake form.
- **SC-002**: 100% of generated PDFs are free of personally identifiable data — validated by automated pre-generation check.
- **SC-003**: The composite Data Quality Score in Entregável 2 matches the weighted average of the five dimension scores with zero rounding error.
- **SC-004**: 100% of generated Viability Assessments cover at least three catalog tasks when sufficient client objective data is available.
- **SC-005**: The 90-day roadmap in Entregável 4 sequences all gaps with declared dependencies in correct topological order.
- **SC-006**: Clients who receive the full five-deliverable package sign the Termo de Aceite within the 5-business-day window at a rate of ≥ 90%.
- **SC-007**: Generated PDFs render correctly across standard PDF viewers (Adobe Acrobat, macOS Preview, Google Drive PDF viewer) without layout breakage.

---

## Assumptions

- Both DIAG-001 ICP variants (E-commerce and B2B SaaS) share the same five-deliverable structure; ICP-specific content is additive, not structurally different.
- Analysts will supply intake data via a structured form or structured data extract; the system does not connect directly to client production systems.
- The slide deck for Entregável 4 is a template-driven output with five fixed slides; custom slides beyond the five are out of scope for v1.
- The Entregável 5 session itself (the video call) is conducted externally; the system only generates the brief and tracks the recording link, not the call infrastructure.
- Pricing tiers (Standard / Complex / Custom) affect scope qualifiers but do not alter the deliverable structure; pricing fields are left as placeholders and are not rendered in client-facing PDFs.
- Brazilian Portuguese is the only supported output language for v1; English/Spanish translation (mentioned as an add-on in DIAG-001) is out of scope for this specification.
- LGPD conformance validation is a pre-generation check based on pattern matching against known PII patterns (CPF format, email, phone); a full legal LGPD audit is out of scope.
