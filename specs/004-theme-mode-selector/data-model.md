# Data Model: Dark / Light Mode Selector

**Feature**: 004-theme-mode-selector | **Date**: 2026-05-29

This feature introduces no new persistent data structures in the Python generator — all new "data" is either CSS tokens (static strings) or JSON arrays embedded in HTML attributes. The entities below represent the structures the generator must produce and the client-side JS must consume.

---

## Entity: ThemePalette

A complete set of Chart.js color values for one theme mode. Defined in Python as a `TypedDict` in `shared/generators/theme_palette.py` and consumed by chart builders to produce the embedded color arrays.

```python
class ThemePalette(TypedDict):
    risk_tiers: list[str]       # 4 colors: [critical, high, medium, low]
    channel_series: list[str]   # up to 8 colors for multi-channel charts
    trend_primary: str          # main line / area fill color
    trend_secondary: str        # secondary axis line color (MRR / conversion rate)
    reference_line: str         # average / 45° reference line color
    grid_color: str             # chart grid line color (very low opacity in both modes)
    tick_color: str             # axis tick label color
    tooltip_bg: str             # tooltip background color
    tooltip_text: str           # tooltip text color
```

**Dark palette values** (matches existing 003 design system):

```python
DARK_PALETTE = ThemePalette(
    risk_tiers=["#e05252", "#e09252", "#d4c45a", "#7db87d"],
    channel_series=["#6b9fd4", "#7db87d", "#c8956a", "#d4a847", "#a07dc8", "#e05252", "#6bd4c8", "#d46b9f"],
    trend_primary="#6b9fd4",
    trend_secondary="#d4a847",
    reference_line="rgba(240,237,232,0.25)",
    grid_color="rgba(255,255,255,0.06)",
    tick_color="rgba(240,237,232,0.45)",
    tooltip_bg="#1a1a1a",
    tooltip_text="#f0ede8",
)
```

**Light palette values** (accessible on `#ffffff` / `#f5f4f0` backgrounds):

```python
LIGHT_PALETTE = ThemePalette(
    risk_tiers=["#c0392b", "#c06010", "#8a7a10", "#2d7a2d"],
    channel_series=["#2563a8", "#2d7a2d", "#9a5a30", "#b8860b", "#7040a0", "#c0392b", "#2a9a90", "#a03070"],
    trend_primary="#2563a8",
    trend_secondary="#b8860b",
    reference_line="rgba(26,26,26,0.20)",
    grid_color="rgba(0,0,0,0.07)",
    tick_color="rgba(26,26,26,0.55)",
    tooltip_bg="#ffffff",
    tooltip_text="#1a1a1a",
)
```

---

## Entity: ThemePreference

Client-side persistence object — not a Python entity, but the contract for what is stored in `localStorage`.

```
key:   "dash-theme-{case_id}"
value: "dark" | "light"
```

**Resolution priority on page load** (highest to lowest):
1. `localStorage.getItem("dash-theme-{case_id}")` — explicit user choice
2. `window.matchMedia("(prefers-color-scheme: light)").matches` — OS preference
3. `"dark"` — default (existing behavior)

---

## Entity: DualPaletteCanvasAttrs

The HTML attributes placed on each `<canvas>` element by the generator. These are the interface between the Python generator and the client-side theme JS.

```python
class DualPaletteCanvasAttrs(TypedDict):
    chart_id: str            # matches canvas element id
    dark_colors: list[str]   # JSON-serialized list of hex colors for dark mode
    light_colors: list[str]  # JSON-serialized list of hex colors for light mode
```

**Rendering** (in Jinja2 template):

```html
<canvas id="{{ chart.chart_id }}"
  data-dark-colors="{{ chart.dark_colors | tojson }}"
  data-light-colors="{{ chart.light_colors | tojson }}">
</canvas>
```

The `chart.dark_colors` and `chart.light_colors` lists have the same length and index correspondence — `dark_colors[i]` and `light_colors[i]` are the two-mode variants for the same dataset `i`.

---

## EmbeddedChart Update

The existing `EmbeddedChart` TypedDict in `shared/generators/models.py` is extended with two new fields:

```python
class EmbeddedChart(TypedDict):
    chart_id: str
    title: str
    config: dict            # Chart.js config (existing — uses dark palette by default)
    caption: str | None
    dark_colors: list[str]  # NEW: per-dataset colors for dark mode
    light_colors: list[str] # NEW: per-dataset colors for light mode
```

The `config` dict continues to embed dark palette colors (default mode). The `light_colors` list provides the override values applied by JS on theme switch.

---

## State Transitions

```
Page load:
  localStorage has value?  → apply stored value
  OS is light mode?        → apply "light"
  default                  → apply "dark"

Toggle click:
  current = "dark"  → set "dark"→"light", persist, update charts
  current = "light" → set "light"→"dark", persist, update charts

localStorage unavailable:
  toggle still works for the session; no persistence error shown
```
