# Quickstart: Dark / Light Mode Selector

**Feature**: 004-theme-mode-selector | **Date**: 2026-05-29

This feature extends the dashboard generator from `003-client-case-dashboard`. Re-generate any case dashboard to get the theme toggle.

---

## Prerequisites

- `003-client-case-dashboard` implementation complete (generator, templates, assets)
- QA Gate 4 passed for the target case (same requirement as before)
- Python 3.11+ with project dependencies installed

---

## Regenerate a Dashboard With Theme Toggle

```bash
# Regenerate — same command as before; output now includes the theme toggle
python shared/generators/dashboard_generator.py --case-id dp-pet-001

# All three cases
python shared/generators/dashboard_generator.py --case-id dp-pet-001
python shared/generators/dashboard_generator.py --case-id dp-moda-001
python shared/generators/dashboard_generator.py --case-id dp-saas-001
```

The generated `dashboard_client.html` now contains the toggle button, both CSS token sets, and dual chart color arrays.

---

## Verify Theme Toggle Works

```bash
# Open in browser
open cases/dp-pet-001/outputs/dashboard_client.html
```

1. Page loads in dark mode (default)
2. Click the ☀ / 🌙 button in the header
3. Entire page switches to light mode — background becomes off-white, text becomes dark, chart colors update
4. Close the tab. Reopen the file. Light mode is still active.
5. Click toggle again → dark mode restored

---

## Run Tests

```bash
# New test file for theme feature
pytest tests/generators/test_theme_selector.py -v

# Full suite (includes existing generator tests)
pytest tests/generators/ -v
```

The theme test suite verifies:
- Both CSS token sets present in rendered HTML
- Toggle button with correct ARIA attributes present
- Every `<canvas>` has `data-dark-colors` and `data-light-colors` with matching lengths
- `window.dashCharts` registry initialization present
- `CASE_ID` JS variable defined before theme init script

---

## What Changed in the Generator

| File | Change |
|------|--------|
| `shared/generators/theme_palette.py` | NEW: `DARK_PALETTE` and `LIGHT_PALETTE` constants |
| `shared/generators/builders/chart_builder_base.py` | ADD: `build_dual_palette_canvas_attrs()` helper |
| `shared/generators/builders/charts/*.py` | UPDATE: all chart builders now return `dark_colors` and `light_colors` in `EmbeddedChart` |
| `shared/generators/models.py` | UPDATE: `EmbeddedChart` gets `dark_colors` + `light_colors` fields |
| `shared/assets/client-dashboard/styles/dashboard.css` | ADD: `:root[data-theme="light"]` block |
| `shared/templates/client-dashboard/modules/header.html.j2` | ADD: toggle button component |
| `shared/templates/client-dashboard/dashboard.html.j2` | ADD: `CASE_ID` const, `dashCharts` registry, theme init + toggle JS |
| `shared/generators/validator.py` | ADD: 7 new checks per theme-toggle.md contract |

---

## Troubleshooting

| Issue | Cause | Fix |
|-------|-------|-----|
| Toggle button not visible | Template not updated | Check `header.html.j2` has `<button id="theme-toggle">` |
| Charts don't change color on toggle | `data-*-colors` attrs missing | Verify chart builders return `dark_colors` + `light_colors`; check `DashboardValidator` output |
| Light mode has wrong background color | CSS override block missing | Check `dashboard.css` has `:root[data-theme="light"]` with `--bg` and `--surface` |
| Theme resets on reload | localStorage blocked | Expected in private browsing; session-only behavior is by spec |
| `DashboardValidator: palette parity violation` | `dark_colors` and `light_colors` differ in length | Fix the affected chart builder — both arrays must have equal length |
