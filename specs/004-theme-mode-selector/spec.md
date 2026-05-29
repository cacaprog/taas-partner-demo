# Feature Specification: Dark / Light Mode Selector

**Feature Branch**: `004-theme-mode-selector`

**Created**: 2026-05-29

**Status**: Draft

**Input**: User description: "include a selector for dark or light mode. Adjuste the graphics, font and color for better visualization on each mode"

---

## Overview

The dashboard currently renders exclusively in dark mode. This feature adds a theme mode selector that allows clients to toggle between dark and light presentation modes. Each mode has its own complete set of colors, chart palettes, and typographic weights optimized for legibility and visual clarity in that context — dark mode for low-light environments and reduced eye strain; light mode for bright offices and printed or projected presentations.

The selected theme persists across sessions and is also detected automatically from the client's operating system preference the first time they open the dashboard.

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Switch Between Dark and Light Mode (Priority: P1)

A client opens the dashboard in a bright conference room and finds the dark background hard to read on the projector. They click a toggle in the interface and the dashboard instantly switches to light mode — all charts, text, and backgrounds adapt to the lighter palette without any reload.

**Why this priority**: This is the core deliverable. Without a working toggle that adapts the full visual system, nothing else in this feature makes sense.

**Independent Test**: Open the dashboard in dark mode. Click the theme toggle. The page background becomes light, all chart colors update to the light-mode palette, text becomes dark on light background, and borders and cards render with the light design system tokens — without a page reload. Toggle back to dark — everything reverts correctly.

**Acceptance Scenarios**:

1. **Given** the dashboard is in dark mode, **When** the client clicks the theme toggle, **Then** the entire page — background, cards, text, charts, borders, and sidebar — immediately switches to light mode presentation.
2. **Given** the dashboard is in light mode, **When** the client clicks the toggle again, **Then** the page switches back to dark mode with all elements correctly styled.
3. **Given** a chart with risk-tier colors is visible, **When** the theme switches, **Then** the chart colors remain semantically meaningful (red = critical, green = low risk) but are adjusted for legibility on the new background.
4. **Given** the theme toggle is visible, **When** the client looks at it, **Then** they can identify the current mode and the action it will perform (clear iconography or label).

---

### User Story 2 - Theme Preference Persists Across Sessions (Priority: P1)

A client who prefers light mode opens the dashboard, switches to light, closes the tab, and reopens the file two days later — the dashboard loads in light mode without them needing to toggle again.

**Why this priority**: A mode selector with no memory forces the user to repeat the action every visit. Persistence is what makes the feature actually useful.

**Independent Test**: Switch to light mode. Close and reopen the dashboard HTML file. Confirm the dashboard opens in light mode. Clear browser storage, reopen — dashboard falls back to OS preference or dark mode default.

**Acceptance Scenarios**:

1. **Given** the client switches to light mode, **When** they close and reopen the dashboard, **Then** the dashboard loads in light mode without any toggle interaction.
2. **Given** no saved preference exists, **When** the client's operating system is set to light mode, **Then** the dashboard opens in light mode automatically.
3. **Given** no saved preference exists and the OS is in dark mode, **When** the dashboard opens, **Then** it renders in dark mode (the existing default).
4. **Given** a saved preference exists, **When** the OS mode changes, **Then** the saved preference takes precedence over the OS setting.

---

### User Story 3 - Light Mode Charts Are Legible and Visually Accurate (Priority: P2)

A client viewing the dashboard in light mode can read all chart values clearly — the chart colors have sufficient contrast against the light background, trend lines are distinguishable from each other, and risk tiers (critical/high/medium/low) are still easy to tell apart at a glance.

**Why this priority**: A light mode with chart colors designed for dark backgrounds is worse than useless — risk tiers could be illegible or misleading. The charts need a dedicated light-mode palette.

**Independent Test**: Switch to light mode. Open the churn trend chart and risk distribution chart. All data series are clearly distinguishable from each other and from the background. The critical-risk color reads as clearly alarming (not washed out). The risk distribution bar chart labels are readable without straining.

**Acceptance Scenarios**:

1. **Given** the dashboard is in light mode, **When** the risk distribution chart renders, **Then** each risk tier bar (Critical / High / Medium / Low) has a color that meets 3:1 contrast ratio against the light background.
2. **Given** the dashboard is in light mode, **When** the trend chart renders with multiple data series, **Then** the two series (churn rate and MRR at risk) are visually distinct — not blending into each other or the background.
3. **Given** the dashboard is in light mode, **When** the cohort retention curve shows up to 6 channel lines, **Then** each channel line is distinguishable without relying solely on color (line style or weight variation is acceptable as a supplement).

---

### User Story 4 - Light Mode Typography Is Comfortable to Read (Priority: P2)

A client reading a long list of customer records in the score table finds the light-mode text comfortable to scan — font weights, sizes, and line heights are adjusted appropriately for a light background, avoiding the thin-on-white effect where dark-theme font weights look too light in light mode.

**Why this priority**: The dashboard uses a display font (Fraunces) that renders beautifully on dark at weight 300–400 but can appear too light on white. A simple color swap is insufficient; weight or opacity must be adjusted for readability.

**Independent Test**: Switch to light mode. View the score table with 20 rows. Read the "Sinal principal" column (small text). The text is clearly legible with good contrast. KPI values in Fraunces render at an appropriate weight — not spindly, not too heavy.

**Acceptance Scenarios**:

1. **Given** the dashboard is in light mode, **When** the score table renders with small-text columns, **Then** body text contrast is at least 4.5:1 against the light background (WCAG AA).
2. **Given** the dashboard is in light mode, **When** KPI display values render in Fraunces, **Then** the font weight is visibly bolder than in dark mode — making the numbers pop against the light surface.
3. **Given** the dashboard is in light mode, **When** secondary and muted text (source labels, timestamps) renders, **Then** it remains readable (at least 3:1 contrast) — not invisible against the background.

---

### Edge Cases

- What if a client opens the dashboard on a browser that does not support the OS dark mode API (`prefers-color-scheme`)? The dashboard defaults to dark mode and the toggle still works — no detection error or broken state.
- What if browser storage (localStorage) is blocked or unavailable (e.g., private browsing)? The toggle still works for the current session; persistence silently degrades — no error message shown to the client.
- What if a client is viewing on a very small screen (768px tablet)? The theme toggle must still be accessible — not hidden under an overflow or collapsed behind a menu.
- What if the dashboard is printed to PDF from light mode? The print stylesheet should preserve light mode colors and suppress dark backgrounds — charts and text remain legible in the printed document.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The dashboard MUST include a visible, clearly labeled theme toggle control accessible from every page of the dashboard without navigation.
- **FR-002**: Clicking the theme toggle MUST switch the entire dashboard — all pages, all charts, all typographic elements, and all interactive controls — to the opposite mode without a page reload.
- **FR-003**: The dashboard MUST include a complete light-mode design token set: distinct values for background, surface, border, text, muted text, and all semantic colors (success, warning, danger, info) optimized for a light background.
- **FR-004**: The dashboard MUST include a light-mode chart color palette: each risk tier and data series has a variant color with at least 3:1 contrast against a light background.
- **FR-005**: In light mode, KPI display values (Fraunces font) MUST use a heavier font weight than in dark mode to maintain visual hierarchy against the lighter surface.
- **FR-006**: The selected theme MUST be persisted across sessions so the dashboard reopens in the client's last chosen mode.
- **FR-007**: If no saved preference exists, the dashboard MUST detect the client's OS-level color scheme preference and apply the matching mode on first load.
- **FR-008**: The theme toggle MUST be keyboard-accessible and operable without a mouse.
- **FR-009**: All text elements in light mode MUST meet WCAG 2.1 AA contrast requirements: 4.5:1 for body text, 3:1 for large text and secondary labels.
- **FR-010**: The theme selection MUST apply consistently across all dashboard modules — overview, churn, cohort, segmentation, lead scoring, diagnostics, and timeline.

### Key Entities

- **Theme Mode**: A named presentation mode (`dark` or `light`) with a complete set of design tokens — background colors, surface colors, text colors, border colors, semantic colors, chart palettes, and typography weight adjustments.
- **Theme Preference**: The stored client choice (dark or light) that overrides the OS default on subsequent visits.
- **Chart Palette**: A set of distinct, accessible colors for data series, risk tiers, and reference lines, calibrated for legibility against the mode's background color.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Theme switch completes and the full visual system updates in under 100ms from toggle click — no visible lag or flash of unstyled content.
- **SC-002**: All text elements in light mode pass WCAG 2.1 AA contrast check (4.5:1 body, 3:1 large/secondary) — verifiable with a contrast audit tool against the light background.
- **SC-003**: All chart data series in light mode are distinguishable from each other and from the background — verified by visual review at 1280px.
- **SC-004**: Theme preference survives browser close and reopen — verified by switching to light mode, closing, reopening, and confirming light mode is active.
- **SC-005**: OS preference is respected on first load — verified by setting OS to light mode, opening a fresh dashboard with no stored preference, and confirming light mode is active.
- **SC-006**: The theme toggle is reachable via keyboard Tab navigation and activatable via Enter or Space — verified by keyboard-only interaction test.

---

## Assumptions

- The dark mode design token set (already defined in the 003 spec) remains unchanged — the light mode set is additive, not a replacement.
- The toggle is a single control on the dashboard (not per-module) since the entire visual system changes at once.
- The light mode background palette uses white / off-white surfaces (e.g., `#ffffff` surface, `#f5f5f5` background) — a warm or cool off-white will be chosen at implementation time for reduced eye strain.
- Chart colors in light mode are variants of the same semantic hues (red for critical risk, green for low risk) adjusted for contrast — the semantic meaning does not change between modes.
- Print-to-PDF is a nice-to-have: the light mode CSS will be structured so that a `@media print` block can suppress dark backgrounds, but full print optimization is out of scope for this spec.
- This feature does not add per-module or per-chart independent theme overrides — the mode is global and applies uniformly.
- The toggle control location is decided during design/planning; the spec only requires it be accessible from every page.
