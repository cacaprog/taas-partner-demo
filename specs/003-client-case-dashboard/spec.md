# Feature Specification: Client Case Dashboard

**Feature Branch**: `003-client-case-dashboard`

**Created**: 2026-05-29

**Status**: Draft

---

## Overview

A clean, minimalistic web dashboard delivered to each Design Partner client as a self-contained HTML page. The dashboard gives the client a single place to view their case progress, access all deliverables, and read key insights — without requiring any login, external service, or technical knowledge.

Each case (DP-PET-001, DP-MODA-001, DP-SAAS-001) generates one dashboard instance tailored to its contracted tasks. The client accesses it via a shared Google Drive link or directly in browser.

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - View Case Deliverables (Priority: P1)

A client opens their dashboard and immediately understands which deliverables are ready, which are in progress, and what actions they should take next.

**Why this priority**: The primary reason the client accesses the dashboard at all is to see their outputs. If this doesn't work cleanly, nothing else matters.

**Independent Test**: Open the dashboard HTML file in a browser. All deliverables for the contracted tasks are listed with their current status. At least one deliverable is marked as ready and is accessible.

**Acceptance Scenarios**:

1. **Given** the dashboard is opened in a browser, **When** the page loads, **Then** the client sees a summary card for each contracted task (DIAG-001, RETEN-001, and the case-specific task) with a clear status indicator (Ready / In Progress / Pending).
2. **Given** a deliverable is marked as Ready, **When** the client clicks on it, **Then** they can download or view it (PDF, CSV, or embedded visual).
3. **Given** a deliverable is not yet available, **When** the client sees it listed, **Then** the item is visually distinct (muted) and no broken link is shown.

---

### User Story 2 - Read Key Insights at a Glance (Priority: P1)

A client who is not technical or data-literate opens the dashboard and, without reading any report, understands the most important finding from each task.

**Why this priority**: Clients are decision-makers, not data analysts. The dashboard must surface the "so what" directly.

**Independent Test**: Open the dashboard without any other context. A non-technical observer can identify the top churn risk finding, the key channel performance insight (Pet/Moda) or lead scoring insight (SaaS), and the recommended action — in under 60 seconds.

**Acceptance Scenarios**:

1. **Given** RETEN-001 is complete, **When** the client views the dashboard, **Then** they see: number of customers at high/critical churn risk, the top recommended win-back action, and the model's score date and validity window — without opening any file.
2. **Given** AQUIS-002 is complete (Pet), **When** the client views the channel section, **Then** they see the top-performing acquisition channel by LTV and a one-line budget reallocation recommendation.
3. **Given** EXPAN-001 is complete (Moda), **When** the client views the segmentation section, **Then** they see the number of customers per value tier and the projected LTV uplift for the high-value segment.
4. **Given** AQUIS-001 is complete (SaaS), **When** the client views the lead scoring section, **Then** they see the count of hot/warm/nurture/suppress leads and the top priority action for the SDR team.

---

### User Story 3 - Navigate Between Tasks (Priority: P2)

A client who contracted multiple tasks can navigate between sections without losing context or reloading the page.

**Why this priority**: Each case has 3 tasks. Navigation must be fluid so clients don't get confused about which task they're looking at.

**Independent Test**: The dashboard has clear section separators or tabs for each task. Clicking between them updates the visible content without a page reload. The active section is visually indicated.

**Acceptance Scenarios**:

1. **Given** the client is on the DIAG-001 section, **When** they click RETEN-001, **Then** the view shifts to the retention section with its deliverables and insights.
2. **Given** the client is on any task section, **When** they look at the navigation, **Then** they can see which tasks are complete (checkmark or similar) and which are pending.

---

### User Story 4 - Access Score File and Report (Priority: P2)

A client who needs to import the score file into their ESP/CRM can find, download, and understand the score file from the dashboard without any email exchange.

**Why this priority**: The score file is the core operational deliverable. Reducing friction in accessing it reduces post-handoff support.

**Independent Test**: From the dashboard, download the churn score CSV. Open it and confirm it contains all required fields as defined in the score file schema.

**Acceptance Scenarios**:

1. **Given** the score file is available, **When** the client clicks the download button, **Then** a correctly named CSV file downloads with all required fields populated.
2. **Given** the client reads the score file section, **When** they look at the import instructions, **Then** they find a brief (max 3 steps) guide to importing into their specific ESP/CRM (Klaviyo for Pet/Moda, HubSpot/Salesforce for SaaS).
3. **Given** the model card is available, **When** the client clicks "About this model", **Then** a collapsible section reveals: algorithm type (plain language), key features used, validity period, and performance tier (e.g., "Strong — AUC 0.76").

---

### User Story 5 - Understand Case Timeline (Priority: P3)

A client can see where the project stands relative to the contracted timeline and when to expect each remaining deliverable.

**Why this priority**: Reduces inbound check-in messages and builds trust through transparency.

**Independent Test**: The dashboard shows a timeline or progress indicator with dates for each task phase. Completed phases are clearly marked.

**Acceptance Scenarios**:

1. **Given** the dashboard is open, **When** the client scrolls to the timeline section, **Then** they see a visual timeline with: project start date, DIAG-001 delivery date, main tasks delivery date, and handoff session date.
2. **Given** a task is overdue, **When** the client views the timeline, **Then** the overdue item is flagged with an explanation (e.g., "Awaiting data from your team").

---

### Edge Cases

- What happens when a task is blocked due to data quality issues? The dashboard must show a clear, non-alarming status message without technical jargon.
- How does the dashboard render on mobile? The layout must be usable on tablet-sized screens (768px+); full responsiveness to phone is a nice-to-have.
- What if no deliverables are ready yet (e.g., dashboard shared early)? All sections show gracefully empty states — no broken links or blank spaces.
- What if the same customer appears in multiple churn risk tiers due to a model update? The dashboard shows only the most recent score date and version.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The dashboard MUST be a self-contained HTML file that opens correctly in any modern browser without a server, login, or internet connection.
- **FR-002**: The dashboard MUST adapt its task sections based on the contracted tasks for each case (Pet: DIAG + RETEN + AQUIS-002; Moda: DIAG + RETEN + EXPAN; SaaS: DIAG + AQUIS-001 + RETEN).
- **FR-003**: Each task section MUST display a status indicator: `Ready`, `In Progress`, or `Pending`.
- **FR-004**: For each completed task, the dashboard MUST surface 2–4 key insight metrics inline (without requiring the client to open a file).
- **FR-005**: All downloadable deliverables (score files, PDFs, reports) MUST be accessible from the dashboard via clearly labeled download or view buttons.
- **FR-006**: The RETEN-001 section MUST display: total customers scored, count per risk segment (low/medium/high/critical), score generation date, and validity expiry date.
- **FR-007**: The AQUIS-002 section (Pet) MUST display: top acquisition channel by LTV, D30/D90/D180/D365 LTV values for the top 3 channels, and the budget reallocation recommendation summary.
- **FR-008**: The EXPAN-001 section (Moda) MUST display: number of customers per RFM segment, projected 12- and 24-month LTV for the high-value segment, and segment size as a percentage of the active base.
- **FR-009**: The AQUIS-001 section (SaaS) MUST display: count of leads per priority tier (hot/warm/nurture/suppress), top 5 leads by score (anonymized by company name), and next recommended SDR action.
- **FR-010**: The DIAG-001 section MUST display: number of data sources evaluated, overall data readiness verdict (Approved / Approved with Caveats / Blocked), and a summary of any identified data risks.
- **FR-011**: The score file download button MUST include a collapsible import guide (max 3 steps) specific to the client's known ESP/CRM.
- **FR-012**: The dashboard MUST include a case timeline showing planned and actual delivery dates for each task phase.
- **FR-013**: The dashboard header MUST show: case ID (anonymized or branded), project start date, and primary contact (Cairo Cananéa, Conectivo).
- **FR-014**: The design MUST follow a clean, minimalistic aesthetic: maximum 2 brand accent colors, ample whitespace, no decorative elements that don't carry information.
- **FR-015**: The dashboard MUST render correctly at 1280px wide (desktop) and be usable at 768px (tablet).

### Key Entities

- **Case**: A client engagement instance (dp-pet-001, dp-moda-001, dp-saas-001) containing a set of contracted tasks and their deliverables.
- **Task**: A unit of analytical work (DIAG-001, RETEN-001, AQUIS-001, AQUIS-002, EXPAN-001) with a defined set of outputs and a status.
- **Deliverable**: A concrete output artifact (score file, report, dashboard embed, playbook) associated with a task, with a type, format, status, and download link.
- **Insight Metric**: A key quantitative or qualitative finding surfaced inline in the dashboard (e.g., "347 customers at critical churn risk").
- **Timeline Event**: A milestone in the case lifecycle with a planned date, actual date, and status.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A non-technical client can identify their most critical finding from each completed task in under 60 seconds without opening any external file.
- **SC-002**: All deliverables accessible from the dashboard open or download correctly in a single click, with zero broken links at handoff.
- **SC-003**: The dashboard renders without visual errors or layout breaks in Chrome, Firefox, and Safari at 1280px width.
- **SC-004**: Post-handoff, zero inbound requests for deliverable files that were already available in the dashboard (measured per case).
- **SC-005**: Client NPS for the delivery experience is ≥ 8 (out of 10) across all three cases, with the dashboard cited as a contributing factor.
- **SC-006**: The dashboard file size is under 5MB self-contained (all charts and data embedded), allowing it to be shared via Google Drive without load issues.
- **SC-007**: A new case dashboard can be generated from its data outputs in under 30 minutes using the established template.

---

## Assumptions

- Each client receives their own isolated dashboard instance — there is no multi-tenant login system.
- The dashboard is a static HTML file (no backend, no live data sync); data is embedded at generation time.
- Clients use Klaviyo (Pet/Moda) or HubSpot/Salesforce (SaaS) as their primary ESP/CRM — import guides are tailored to these.
- The dashboard is delivered via a shared Google Drive link — no CDN or hosting infrastructure is required.
- Dashboards are generated after QA Gate 4 passes — the spec does not cover partial or pre-QA previews.
- The embedded charts (churn distribution, LTV by channel, segment breakdown) are interactive (hover tooltips) but do not require internet to render — all visualization logic is self-contained.
- Branding uses Conectivo's color palette and typography; a brand guideline reference will be provided before implementation.
- The dashboard is read-only — clients cannot edit, filter, or re-run analyses from the interface.
- Mobile (< 768px) support is out of scope for MVP; tablet (768px+) is a minimum requirement.
