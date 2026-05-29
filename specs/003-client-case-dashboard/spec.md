# Feature Specification: Client Case Analytics Dashboard

**Feature Branch**: `003-client-case-dashboard`

**Created**: 2026-05-29

**Status**: Draft

**Input**: User description: "based on @project/dashboard-spec.md"

---

## Overview

An interactive analytics dashboard delivered to each Design Partner client as a self-contained web interface. Each client accesses a personalized instance that surfaces only the modules for the tasks they contracted — no empty sections, no locked upgrades, no placeholders. The dashboard is the primary interface through which clients take data-driven business decisions based on the outputs of the TaaS tasks.

The dashboard has three goals, in priority order: (1) enable immediate operational actions (export a churn list, prioritize SDR calls); (2) track KPI evolution over time (12-week trends); (3) demonstrate concrete ROI from contracted tasks.

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Take Immediate Action on Churn Risk (Priority: P1)

A marketing manager opens the dashboard on Monday morning and, without any briefing, identifies the highest-risk customer segment, selects those customers, and exports a targeted list to their ESP in under 5 minutes.

**Why this priority**: The core commercial promise is operational impact. If the decision-maker cannot act directly from the dashboard, the task output has no leverage.

**Independent Test**: Open the dashboard for a case with RETEN-001. Navigate to the churn section. Apply a "Critical only" filter. Select all filtered customers. Export to CSV. The file contains customer IDs, scores, and recommended actions — ready to upload to Klaviyo or HubSpot.

**Acceptance Scenarios**:

1. **Given** RETEN-001 is complete, **When** the dashboard loads, **Then** the overview shows customers at critical risk, MRR at risk, and churn rate — all with explicit time windows — without opening any file.
2. **Given** the churn section is open, **When** the client filters by "Critical" tier, **Then** the score table updates instantly (under 50ms) to show only critical-tier customers with score, ticket value, days at risk, top signal, and recommended action.
3. **Given** customers are selected in the score table, **When** the client clicks "Export selected", **Then** a CSV file downloads containing all score file fields, formatted for direct import into the client's ESP/CRM.
4. **Given** the data was last updated more than 7 days ago, **When** the client views any section, **Then** a visible warning indicates data staleness so the client does not act on outdated scores.

---

### User Story 2 - Read Key Findings Without Opening Files (Priority: P1)

A C-level executive opens the dashboard during a 5-minute stand-up and recites the top 3 business findings from each contracted task — without downloading or reading any report.

**Why this priority**: Executives who cannot extract insight from the dashboard in one glance will fall back to email and spreadsheets, defeating the product's purpose.

**Independent Test**: Open the dashboard overview page. A non-technical observer identifies: (a) the biggest churn risk figure with its time window, (b) the best-performing acquisition channel, (c) the key recommendation — all visible without scrolling past the fold.

**Acceptance Scenarios**:

1. **Given** the dashboard loads, **When** the client views the overview, **Then** they see a KPI strip with the most critical metric from each contracted task, each with its value, time window, and week-over-week delta.
2. **Given** a KPI is trending negatively, **When** the client reads its delta, **Then** the color and direction indicate bad vs. good movement semantically (churn rising = red; LTV rising = green).
3. **Given** AQUIS-002 is complete, **When** the client views the cohort section, **Then** they see the top channel by LTV, its D30/D90/D180/D365 values, and a one-line budget reallocation recommendation — without opening any external document.
4. **Given** DIAG-001 is complete, **When** the client views the diagnostics section, **Then** they see the overall data readiness verdict, number of sources evaluated, and any blocker gaps — in plain business language.

---

### User Story 3 - Navigate Between Contracted Modules (Priority: P2)

A client contracted for three tasks navigates fluidly between the Churn, Cohort, and Diagnostics sections without encountering empty states, locked features, or navigation confusion.

**Why this priority**: Multi-task clients need coherent navigation. A confused client calls Conectivo instead of working independently.

**Independent Test**: Open the dashboard. Verify that only sections for contracted tasks appear in the sidebar. Click through each section. No section is empty, locked, or shows placeholder content.

**Acceptance Scenarios**:

1. **Given** a client contracted DIAG-001, RETEN-001, and AQUIS-002, **When** the sidebar renders, **Then** only those three modules (plus the overview) appear — no locked or empty modules for uncontracted tasks.
2. **Given** the client is viewing the Churn section, **When** they click Cohort in the sidebar, **Then** the Cohort module loads with its data and the sidebar highlights the active section.
3. **Given** global filters (period, channel, segment) are applied, **When** the client navigates to a different module, **Then** relevant filters persist across the navigation without requiring re-selection.

---

### User Story 4 - Monitor Data Freshness and Source Provenance (Priority: P2)

A client who questions the validity of a metric can trace it to its source data, see when it was last updated, and understand whether to trust it for a decision being made today.

**Why this priority**: Data credibility is a precondition for action. If clients don't trust the numbers, they don't use the dashboard.

**Independent Test**: Hover over any KPI. A tooltip appears showing: source system(s), date of last data extract, and the model/analysis version used. No number appears without a timestamp.

**Acceptance Scenarios**:

1. **Given** any KPI card is visible, **When** the client hovers over it, **Then** a tooltip shows the source system, the date the data was extracted, and the analysis version.
2. **Given** the page header is visible, **When** the client looks at the freshness indicator, **Then** they see the last run date/time, the data sources consulted, and the next scheduled run.
3. **Given** data is 7–14 days old, **When** the client views any module, **Then** an amber indicator warns of potential staleness — but does not block access.

---

### User Story 5 - Explore Trends Over 12 Weeks (Priority: P2)

An analyst at the client company explores how churn risk or lead pipeline has evolved week-by-week over the past 12 weeks, toggling between absolute counts and percentages.

**Why this priority**: Single-point KPIs answer "what is it now"; trend charts answer "is it improving?" — the second question is what determines whether to continue or change strategy.

**Independent Test**: Open the Churn section. The 12-week trend chart renders with labeled axes, hover tooltips, and working toggles between "% at risk", "absolute count", and "MRR at risk".

**Acceptance Scenarios**:

1. **Given** the churn evolution chart is visible, **When** the client toggles to "MRR at risk", **Then** the chart updates to show MRR values on a secondary axis without page reload.
2. **Given** the client is on the cohort section, **When** they view the retention curve by channel, **Then** each channel has its own line, a legend is visible, and the client can toggle individual channels on/off.
3. **Given** a notable business event occurred during the 12-week window, **When** the event marker is visible on the timeline chart, **Then** the client can hover over it to read the event label.

---

### User Story 6 - Filter Data by Segment or Channel (Priority: P3)

A client filters the dashboard by acquisition channel to understand whether the churn risk is concentrated in customers from a specific channel, then exports that filtered list.

**Why this priority**: Cross-cutting filters turn the dashboard from a read-only report into a diagnostic tool.

**Independent Test**: Apply the "Instagram" channel filter from the sidebar. All modules update to show only data for Instagram-acquired customers. The active filter is visible as a chip. Export from the score table produces only filtered records.

**Acceptance Scenarios**:

1. **Given** a channel filter is active, **When** the client views the churn score table, **Then** only customers acquired through that channel are shown, and the record count reflects the filtered subset.
2. **Given** two or more filters are active, **When** the client looks at the filter bar, **Then** each active filter appears as a chip and a "Clear all" button is visible.
3. **Given** a filter is applied, **When** the client navigates to a different module, **Then** the filter remains active and visible in the new module's context.

---

### Edge Cases

- What happens when a task is complete but has no customers in a given risk tier? The section renders with a contextual empty-state message (e.g., "No customers at critical risk this week — check back after the next score run").
- What if a client accesses the dashboard before any task is complete? The overview renders with task-level status cards (Pending / In Progress / Ready), and sections with no data show an explicit "Analysis pending" state — no broken charts.
- What if the score run was for a subset of the customer base (e.g., 97% coverage)? A coverage notice is shown inline: "Score covers 97% of active customers — 3% excluded due to insufficient history."
- What happens if the period filter produces no data (e.g., custom range before project start)? An explicit "No data available for this period" message appears instead of empty charts.
- How does the dashboard behave at tablet width (768px)? The layout switches to a single-column view, tables enable horizontal scroll, and the sidebar collapses to a top navigation.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The dashboard MUST display only the modules corresponding to the tasks contracted by each client — no locked, empty, or placeholder sections for uncontracted tasks.
- **FR-002**: Every metric displayed MUST include an explicit time window and last-updated date — no bare numbers without temporal context.
- **FR-003**: The dashboard MUST support a global period selector (current week / last 4 weeks / last 12 weeks / custom) that propagates to all modules on the active page.
- **FR-004**: The dashboard MUST support secondary filters (channel, segment, account tier, CS owner) rendered as chips; active filters MUST persist across page navigation and survive page reload.
- **FR-005**: Each KPI card MUST surface a delta indicator (vs. previous period) with semantically correct color coding — negative movement on bad-direction metrics displays in red; positive movement displays in green.
- **FR-006**: The RETEN-001 module (Ecommerce) MUST provide: a 12-week trend chart of churn rate and MRR at risk; a risk distribution breakdown (Critical / High / Medium / Low); a filterable, sortable customer score table; a win-back pipeline segmented by reactivation potential; and a CSV export of any selection.
- **FR-007**: The RETEN-001 module (SaaS) MUST provide: a 12-week MRR-at-risk trend; a donut chart of MRR by risk tier; a filterable account list sorted by renewal date × churn score; and a CS owner filter.
- **FR-008**: The AQUIS-002 module MUST provide: an LTV-by-channel table (D30/D90/D180/D365 + CAC + payback); a retention curve chart with one line per channel; and a budget reallocation recommendation table with exportable output.
- **FR-009**: The EXPAN-001 module MUST provide: a segment grid (Champion, Loyal, Potential, New, At Risk, Hibernating, Lost) with per-segment metrics; a Pareto chart of revenue vs. customer base; and projected LTV by segment for 12m and 24m horizons.
- **FR-010**: The AQUIS-001 module (SaaS) MUST provide: a lead queue organized by tier (Hot / Warm / Nurture / Suppress) with count and week-over-week delta per tier; a sortable lead table with score, top signal, SLA, and recommended action; and a 12-week pipeline evolution chart.
- **FR-011**: The DIAG-001 module MUST provide: a source scorecard table (Completude / Consistência / Temporalidade / Granularidade / LGPD / Nota) per data source; a gap list with severity (Blocker / Risk / Info), impact, and resolution recommendation; and a task viability matrix (Viable / Conditional / Not Viable per task).
- **FR-012**: The header MUST show a freshness indicator with the last run date/time, sources consulted, and a status (Updated / Attention / Stale / Processing) — with an expandable tooltip detailing each source's last update date and the next scheduled run.
- **FR-013**: All score tables MUST support: pagination (20 rows default, configurable 10/20/50); column sort (click-to-toggle asc/desc); multi-row selection with a counter showing selected count and MRR; and batch CSV export.
- **FR-014**: The dashboard MUST render correctly at 1280px (full layout) and be usable at 768px (single-column with horizontal-scroll tables).
- **FR-015**: The overall freshness status MUST degrade to "Attention" after 7 days (weekly tasks) or 35 days (monthly tasks), and to "Stale" after 14 days or 45 days respectively.

### Key Entities

- **Client Configuration**: Per-client settings defining the contracted tasks, vertical, data sources, cadence, and timezone — determines which modules render and how they are labeled.
- **Task Module**: A self-contained dashboard section corresponding to one contracted task (e.g., RETEN-001), with its own set of visualizations, filters, and exports.
- **KPI Card**: A single metric with value, delta, time window, and source tooltip — the atomic unit of the dashboard's overview layer.
- **Score Record**: An individual customer or lead entry in a score table, with score, tier, signals, and recommended action.
- **Trend Series**: A time-indexed dataset (weekly or monthly) used to render evolution charts — 12 weeks for weekly tasks, up to 12 months for monthly tasks.
- **Data Freshness Metadata**: Per-run metadata recording last run timestamp, source system extract dates, model versions, score coverage, and next scheduled run.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A non-technical client identifies the top finding from each contracted completed task in under 60 seconds from dashboard load — without opening any external file.
- **SC-002**: A client exports a filtered, ESP-ready customer list (score + tier + recommended action) in under 3 minutes from dashboard load, without assistance.
- **SC-003**: Every visible metric has an associated time window and data source — zero metrics displayed without temporal context, as validated in a content audit.
- **SC-004**: The dashboard renders without visual errors or layout breaks in Chrome, Firefox, and Safari at 1280px; all tables are usable at 768px.
- **SC-005**: Applying or clearing a filter updates all visible module content in under 50ms (no perceptible lag for datasets up to 10,000 rows).
- **SC-006**: Post-handoff, zero inbound requests for deliverable files that are already surfaced in the dashboard — measured per case over the first 30 days.
- **SC-007**: Client satisfaction with the delivery experience scores ≥ 8/10, with the dashboard cited as a contributing factor in post-engagement feedback.
- **SC-008**: A new case dashboard can be generated from its data outputs in under 30 minutes using the established generator template.

---

## Assumptions

- Each client receives an isolated dashboard instance — there is no shared multi-tenant interface or login system.
- Data is embedded at generation time; the dashboard does not make live API calls or require internet after initial load.
- Clients use Klaviyo (Ecommerce) or HubSpot/Salesforce (SaaS) as their primary ESP/CRM — export formats and import guides are tailored to these systems.
- Dashboards are generated after QA Gate 4 passes — the spec does not cover partial or pre-QA previews.
- Filter state is persisted client-side (browser localStorage + URL parameters) — no server-side session management is required.
- The design system (dark theme, Fraunces + DM Sans typography, semantic color scale) is defined in the dashboard design spec and is used as-is — no design iterations are in scope here.
- Mobile (< 768px) support is out of scope for MVP; tablet (768px+) is the minimum supported viewport.
- Chart interactivity (tooltips, toggles, line highlighting) works without internet — all visualization logic is bundled in the self-contained file.
- The vertical (Ecommerce vs. SaaS) determines which module variants and filter options render — a single client always belongs to exactly one vertical.
