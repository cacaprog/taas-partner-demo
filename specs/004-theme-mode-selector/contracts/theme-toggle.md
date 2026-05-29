# Contract: Theme Toggle

**Feature**: 004-theme-mode-selector | **Date**: 2026-05-29

This document defines the interface contract between the Python generator and the client-side theme system embedded in the dashboard HTML.

---

## Generator Output Contract

### CSS Token Sets

The generated HTML MUST contain a `<style>` block that includes both:

1. A `:root` block with all existing dark-mode custom properties (003 design system)
2. A `:root[data-theme="light"]` block that overrides every color custom property with a light-mode value

**Required overrides in the light block** (minimum set; additional properties allowed):

```css
:root[data-theme="light"] {
  --bg, --surface, --surface2,
  --border, --border-em,
  --ink, --muted, --subtle,
  --success, --warning, --danger, --info,
  --risk-critical, --risk-high, --risk-medium, --risk-low
}
```

Violation: any color custom property that appears in `:root` but not in `:root[data-theme="light"]` is a contract violation — the generator MUST surface this via `DashboardValidator`.

### HTML Root Element

The `<html>` element MUST have no `data-theme` attribute at generation time. The attribute is set exclusively by client-side JS (see Toggle Control Contract below).

### Toggle Button

The generated HTML MUST include a `<button id="theme-toggle">` element with:
- `aria-pressed="false"` (initial state — dark mode)
- `aria-label="Alternar para modo claro"` (initial state)
- Both `.icon-sun` and `.icon-moon` child spans with `aria-hidden="true"`
- Reachable via Tab keyboard navigation from every page

### Canvas Dual Palette Attributes

Every `<canvas>` element for a Chart.js chart MUST have:
- `data-dark-colors` attribute: JSON array of hex color strings, one per dataset
- `data-light-colors` attribute: JSON array of hex color strings, same length as `data-dark-colors`

Both arrays MUST have the same length. A mismatch is a contract violation detected by `DashboardValidator`.

### CASE_ID JS Variable

The generated HTML MUST include a `<script>` block that defines:

```js
const CASE_ID = "{{ case.case_id }}";  // e.g., "dp-pet-001"
```

This is used as the localStorage key suffix. It MUST be defined before the theme initialization script runs.

### Chart Registry

The generated HTML MUST include a `<script>` block that initializes:

```js
window.dashCharts = {};
```

Each chart initialization block MUST register the chart instance:

```js
window.dashCharts["{{ chart.chart_id }}"] = {
  chart: new Chart(ctx, config),
  canvas: document.getElementById("{{ chart.chart_id }}")
};
```

---

## Client-Side Behavior Contract

### Theme Initialization (on DOMContentLoaded)

```
1. Read localStorage.getItem("dash-theme-" + CASE_ID)
2. If found → apply value ("dark" or "light")
3. If not found AND window.matchMedia("(prefers-color-scheme: light)").matches → apply "light"
4. Otherwise → apply "dark"
5. Apply = document.documentElement.setAttribute("data-theme", value)
         + update toggle button aria-pressed and aria-label
         + call applyThemeToCharts(value)
```

### Toggle Click

```
1. Read current data-theme from document.documentElement
2. Compute next = current === "light" ? "dark" : "light"
3. document.documentElement.setAttribute("data-theme", next)
4. Update toggle aria-pressed = (next === "light")
5. Update toggle aria-label = next === "light" ? "Alternar para modo escuro" : "Alternar para modo claro"
6. try { localStorage.setItem("dash-theme-" + CASE_ID, next) } catch(e) {}
7. applyThemeToCharts(next)
```

### applyThemeToCharts(theme)

```
For each entry in window.dashCharts:
  1. key = theme === "light" ? "lightColors" : "darkColors"
  2. colors = JSON.parse(entry.canvas.dataset[key])
  3. For each dataset i in entry.chart.data.datasets:
       dataset.backgroundColor = colors[i] ?? dataset.backgroundColor
       dataset.borderColor = colors[i] ?? dataset.borderColor
  4. entry.chart.update("none")  ← no animation; instant color swap
```

---

## Validator Contract

`DashboardValidator.validate(html, case_id)` MUST check:

| Check | Pass condition |
|-------|---------------|
| Light token set present | `html` contains `:root[data-theme="light"]` CSS block |
| All color vars overridden | Every `--bg`, `--surface*`, `--border*`, `--ink`, `--muted`, `--subtle`, `--success`, `--warning`, `--danger`, `--info`, `--risk-*` appears in the light block |
| Toggle button present | `<button id="theme-toggle"` present in `html` |
| Canvas dual palettes | Every `<canvas` tag has both `data-dark-colors` and `data-light-colors` attributes |
| Palette parity | `len(dark_colors) == len(light_colors)` for every canvas |
| Chart registry init | `window.dashCharts = {}` present in `html` |
| CASE_ID defined | `const CASE_ID =` present before theme init script |

Any failing check appends a string to the violations list returned by `validate()`.
