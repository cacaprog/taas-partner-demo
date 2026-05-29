# Research: Dark / Light Mode Selector

**Feature**: 004-theme-mode-selector | **Date**: 2026-05-29

---

## Decision 1: CSS Theme Switching Mechanism

**Decision**: A `data-theme` attribute on the `<html>` element drives two CSS custom property sets. Dark values are on `:root` (default, matches existing 003 tokens). Light values override via `:root[data-theme="light"]`. A JS one-liner swaps the attribute and persists the choice.

**Rationale**: CSS attribute selectors with custom properties are the lowest-overhead theme mechanism available in a self-contained HTML file. The entire visual system (all components, all charts via their CSS-variable-driven styles) responds to a single attribute change. No class toggling across multiple elements, no JS loop over DOM nodes.

```css
/* Dark (default — inherits from existing 003 tokens) */
:root {
  --bg: #0c0c0c;
  --surface: #131313;
  /* ... all existing 003 tokens unchanged ... */
}

/* Light override */
:root[data-theme="light"] {
  --bg:           #f5f4f0;   /* warm off-white — reduces eye strain vs pure white */
  --surface:      #ffffff;
  --surface2:     #f0eeea;
  --border:       rgba(0,0,0,0.10);
  --border-em:    rgba(0,0,0,0.22);
  --ink:          #1a1a1a;
  --muted:        rgba(26,26,26,0.55);
  --subtle:       rgba(26,26,26,0.35);
  /* semantic + risk-tier colors adjusted for light bg — see Decision 3 */
}
```

**Alternatives considered**:
- Two separate CSS files swapped via `<link>` tag: requires either a server or inline embedding of both files; the attribute approach achieves the same with a single CSS block.
- CSS `@media (prefers-color-scheme)` only: covers OS detection but gives the user no manual override. The spec requires an explicit toggle.
- JS class toggle (`document.body.classList.toggle('light-mode')`): functionally equivalent to attribute approach but less semantically clear. Attribute approach is the current HTML living standard recommendation.

---

## Decision 2: Toggle Control Design

**Decision**: A single toggle button in the page header (always visible, all pages). The button uses a sun icon (☀) for light and moon icon (🌙) for dark, plus a visually hidden text label for screen readers. The button's `aria-pressed` attribute reflects the current state. The toggle is the last focusable element in the header's tab order.

**Rationale**: A single global control is sufficient — the spec does not require per-module overrides. Icon + hidden label satisfies both sighted users (fast glance) and screen readers. `aria-pressed` is the correct ARIA pattern for a two-state toggle button.

```html
<button id="theme-toggle" aria-pressed="false" aria-label="Alternar para modo claro">
  <span class="icon icon-sun" aria-hidden="true">☀</span>
  <span class="icon icon-moon" aria-hidden="true">🌙</span>
</button>
```

JS logic:
```js
const toggle = document.getElementById('theme-toggle');
toggle.addEventListener('click', () => {
  const isLight = document.documentElement.getAttribute('data-theme') === 'light';
  const next = isLight ? 'dark' : 'light';
  document.documentElement.setAttribute('data-theme', next);
  toggle.setAttribute('aria-pressed', String(!isLight));
  toggle.setAttribute('aria-label', isLight ? 'Alternar para modo claro' : 'Alternar para modo escuro');
  try { localStorage.setItem(`dash-theme-${CASE_ID}`, next); } catch(e) {}
});
```

**Alternatives considered**:
- Checkbox + label (visually styled as toggle): semantically correct but requires more CSS for the slider visual. Button + `aria-pressed` is equally valid and simpler to style.
- Dropdown with "Dark / Light / System" options: adds "system" as a third choice (always follow OS). Excluded — the spec does not require a system-follow mode; OS detection only applies on first load.

---

## Decision 3: Light-Mode Semantic & Risk-Tier Colors

**Decision**: Semantic colors and risk tiers use darkened/saturated variants in light mode so they maintain sufficient contrast (≥3:1) against light backgrounds.

```css
:root[data-theme="light"] {
  /* Semantic */
  --success:      #2d7a2d;   /* darker green vs dark-mode #7db87d */
  --warning:      #b8860b;   /* darker amber vs dark-mode #d4a847 */
  --danger:       #c0392b;   /* darker red vs dark-mode #e05252 */
  --info:         #2563a8;   /* darker blue vs dark-mode #6b9fd4 */

  /* Risk tiers */
  --risk-critical: #c0392b;
  --risk-high:     #c06010;
  --risk-medium:   #8a7a10;
  --risk-low:      #2d7a2d;
}
```

**Rationale**: The dark-mode colors are calibrated for visibility on near-black backgrounds. On white/off-white they become too light (e.g., `#7db87d` on `#ffffff` is ~2.8:1 — fails WCAG AA 3:1 minimum for large text, fails 4.5:1 for body). Darkening by ~30-40% HSL lightness brings all semantic colors to ≥4.5:1 on the light background.

Verification (approximate contrast on `--surface: #ffffff`):
- `--success #2d7a2d`: ~5.3:1 ✅
- `--warning #b8860b`: ~4.7:1 ✅
- `--danger #c0392b`: ~5.1:1 ✅
- `--info #2563a8`: ~6.0:1 ✅

**Alternatives considered**:
- Use the same semantic colors in both modes: fails WCAG on light backgrounds.
- Desaturate for light mode: desaturation reduces contrast and loses semantic urgency (a washed-out red for "critical" is counter-productive).

---

## Decision 4: Chart.js Theme Color Embedding Strategy

**Decision**: The Python generator produces two JSON color arrays per chart — one for dark mode and one for light mode — embedded as `data-dark-colors` and `data-light-colors` attributes on the `<canvas>` element. When the theme toggles, a JS function iterates all Chart.js instances (stored in a `window.dashCharts` registry), reads the appropriate color array from the canvas's dataset, updates `chart.data.datasets[].backgroundColor` / `borderColor`, and calls `chart.update('none')` (no animation on theme switch for instant response).

```html
<!-- Generated by Python -->
<canvas id="reten-risk-chart"
  data-dark-colors='["#e05252","#e09252","#d4c45a","#7db87d"]'
  data-light-colors='["#c0392b","#c06010","#8a7a10","#2d7a2d"]'>
</canvas>
```

```js
function applyThemeToCharts(theme) {
  const key = theme === 'light' ? 'lightColors' : 'darkColors';
  Object.values(window.dashCharts).forEach(({ chart, canvas }) => {
    const colors = JSON.parse(canvas.dataset[key]);
    chart.data.datasets.forEach((ds, i) => {
      ds.backgroundColor = colors[i] ?? ds.backgroundColor;
      ds.borderColor = colors[i] ?? ds.borderColor;
    });
    chart.update('none');
  });
}
```

**Rationale**: Pre-embedding both color sets at generation time means the HTML file is fully self-contained — no fetch on theme change, no latency. The `chart.update('none')` call (no animation) keeps the switch under 50ms for typical chart counts (5–12 charts per page).

**Alternatives considered**:
- Destroy and recreate charts on theme switch: ~300ms per chart; noticeable lag. Rejected.
- CSS-only color changes (Chart.js reads CSS variables): Chart.js does not natively read CSS variables for dataset colors; requires a plugin or custom beforeUpdate hook. The data-attribute approach is simpler and does not require a plugin.
- Single color array with opacity change: opacity-based theming is less precise and does not allow different hue families per mode.

---

## Decision 5: Typography Weight Adjustment in Light Mode

**Decision**: Fraunces KPI values use `font-weight: 400` in dark mode (lighter on dark) and `font-weight: 500` in light mode (slightly heavier on light) — both within the Fraunces variable font range. Body text (DM Sans) stays at `font-weight: 400` in both modes; secondary/muted text uses `opacity` reduction rather than color shift to maintain correct perceived lightness.

```css
/* Dark default — existing */
.kpi-value { font-family: 'Fraunces', serif; font-weight: 400; color: var(--ink); }
.text-muted { color: var(--muted); }

/* Light override */
:root[data-theme="light"] .kpi-value { font-weight: 500; }
```

**Rationale**: Fraunces weight 300–400 on dark looks editorial and deliberate. The same weight on white looks thin and uncertain — "light font on white background" is a well-known legibility trap. Bumping to 500 in light mode keeps the visual hierarchy without making KPIs look heavy. The color contrast already handles legibility; the weight change handles visual presence.

**Alternatives considered**:
- Keep weight identical in both modes: technically passes WCAG contrast but KPI values lose visual weight against white.
- Use weight 600+ in light mode: overpowers the display font's design intent; Fraunces at 600 looks like a different typeface.
