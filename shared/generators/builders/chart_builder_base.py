from __future__ import annotations
import json
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from ..models import EmbeddedChart
    from ..theme_palette import ThemePalette

# Dark-theme palette constants
DARK_PALETTE = {
    "chart_1": "#6b9fd4",
    "chart_2": "#7db87d",
    "chart_3": "#d4a847",
    "chart_4": "#e09252",
    "chart_5": "#9b7fd4",
    "chart_6": "#6bd4c8",
    "risk_critical": "#e05252",
    "risk_high":     "#e09252",
    "risk_medium":   "#d4c45a",
    "risk_low":      "#7db87d",
    "grid":          "rgba(255,255,255,0.06)",
    "tick":          "#5a5a5a",
    "tooltip_bg":    "#1a1a1a",
    "tooltip_text":  "#e8e8e8",
    "surface":       "#131313",
}

SERIES_COLORS = [
    DARK_PALETTE["chart_1"],
    DARK_PALETTE["chart_2"],
    DARK_PALETTE["chart_3"],
    DARK_PALETTE["chart_4"],
    DARK_PALETTE["chart_5"],
    DARK_PALETTE["chart_6"],
]

ChartConfig = dict[str, Any]


def _base_scales(y_title: str = "", x_title: str = "") -> dict:
    return {
        "x": {
            "grid": {"color": DARK_PALETTE["grid"]},
            "ticks": {"color": DARK_PALETTE["tick"]},
            **({"title": {"display": True, "text": x_title, "color": DARK_PALETTE["tick"]}} if x_title else {}),
        },
        "y": {
            "grid": {"color": DARK_PALETTE["grid"]},
            "ticks": {"color": DARK_PALETTE["tick"]},
            **({"title": {"display": True, "text": y_title, "color": DARK_PALETTE["tick"]}} if y_title else {}),
        },
    }


def _base_plugins(title: str = "", legend: bool = False) -> dict:
    return {
        "legend": {"display": legend, "labels": {"color": DARK_PALETTE["tick"]}},
        **({"title": {"display": True, "text": title, "color": DARK_PALETTE["tick"], "font": {"size": 12}}} if title else {}),
        "tooltip": {
            "backgroundColor": DARK_PALETTE["tooltip_bg"],
            "titleColor":      DARK_PALETTE["tooltip_text"],
            "bodyColor":       DARK_PALETTE["tooltip_text"],
            "borderColor":     "rgba(255,255,255,0.1)",
            "borderWidth": 1,
        },
    }


def build_chartjs_line_config(
    labels: list[str],
    datasets: list[dict],
    y_title: str = "",
    x_title: str = "",
    title: str = "",
    legend: bool = True,
    extra_options: dict | None = None,
) -> ChartConfig:
    cfg: ChartConfig = {
        "type": "line",
        "data": {"labels": labels, "datasets": datasets},
        "options": {
            "responsive": True,
            "maintainAspectRatio": False,
            "scales": _base_scales(y_title, x_title),
            "plugins": _base_plugins(title, legend),
        },
    }
    if extra_options:
        cfg["options"].update(extra_options)
    return cfg


def build_chartjs_bar_config(
    labels: list[str],
    datasets: list[dict],
    y_title: str = "",
    x_title: str = "",
    title: str = "",
    horizontal: bool = False,
    stacked: bool = False,
    legend: bool = False,
    extra_options: dict | None = None,
) -> ChartConfig:
    idx_axis = "y" if horizontal else "x"
    cfg: ChartConfig = {
        "type": "bar",
        "data": {"labels": labels, "datasets": datasets},
        "options": {
            "responsive": True,
            "maintainAspectRatio": False,
            "indexAxis": idx_axis,
            "scales": _base_scales(y_title, x_title),
            "plugins": _base_plugins(title, legend),
        },
    }
    if stacked:
        cfg["options"]["scales"]["x"]["stacked"] = True
        cfg["options"]["scales"]["y"]["stacked"] = True
    if extra_options:
        cfg["options"].update(extra_options)
    return cfg


def build_chartjs_doughnut_config(
    labels: list[str],
    data: list[float],
    colors: list[str],
    title: str = "",
    cutout: str = "55%",
    extra_options: dict | None = None,
) -> ChartConfig:
    cfg: ChartConfig = {
        "type": "doughnut",
        "data": {
            "labels": labels,
            "datasets": [{"data": data, "backgroundColor": colors, "borderWidth": 0}],
        },
        "options": {
            "responsive": True,
            "maintainAspectRatio": False,
            "cutout": cutout,
            "plugins": {
                **_base_plugins(title, legend=True),
                "legend": {"display": True, "position": "right", "labels": {"color": DARK_PALETTE["tick"], "font": {"size": 11}}},
            },
        },
    }
    if extra_options:
        cfg["options"].update(extra_options)
    return cfg


# ── T003: Dual-palette canvas helpers ─────────────────────────────────────────

def build_dual_palette_canvas_attrs(chart: "EmbeddedChart") -> dict:
    return {
        "data-dark-colors": json.dumps(chart["dark_colors"]),
        "data-light-colors": json.dumps(chart["light_colors"]),
    }


def validate_palette_parity(chart: "EmbeddedChart") -> None:
    if len(chart["dark_colors"]) != len(chart["light_colors"]):
        raise ValueError(
            f"Palette parity violation for chart '{chart['chart_id']}': "
            f"dark_colors has {len(chart['dark_colors'])} items, "
            f"light_colors has {len(chart['light_colors'])} items"
        )


# ── T004: Palette-aware config builders ───────────────────────────────────────

def build_chartjs_line_config_with_palette(
    labels: list[str],
    datasets: list[dict],
    dark_palette: "ThemePalette",
    light_palette: "ThemePalette",
    palette_field: str = "channel_series",
    y_title: str = "",
    x_title: str = "",
    title: str = "",
    legend: bool = True,
    extra_options: dict | None = None,
) -> tuple[ChartConfig, list[str], list[str]]:
    dark_colors = list(dark_palette[palette_field]) if isinstance(dark_palette[palette_field], list) else [dark_palette[palette_field]]
    light_colors = list(light_palette[palette_field]) if isinstance(light_palette[palette_field], list) else [light_palette[palette_field]]
    config = build_chartjs_line_config(
        labels=labels,
        datasets=datasets,
        y_title=y_title,
        x_title=x_title,
        title=title,
        legend=legend,
        extra_options=extra_options,
    )
    return config, dark_colors[:len(datasets)], light_colors[:len(datasets)]


def build_chartjs_bar_config_with_palette(
    labels: list[str],
    datasets: list[dict],
    dark_palette: "ThemePalette",
    light_palette: "ThemePalette",
    palette_field: str = "channel_series",
    y_title: str = "",
    x_title: str = "",
    title: str = "",
    horizontal: bool = False,
    stacked: bool = False,
    legend: bool = False,
    extra_options: dict | None = None,
) -> tuple[ChartConfig, list[str], list[str]]:
    dark_colors = list(dark_palette[palette_field]) if isinstance(dark_palette[palette_field], list) else [dark_palette[palette_field]]
    light_colors = list(light_palette[palette_field]) if isinstance(light_palette[palette_field], list) else [light_palette[palette_field]]
    config = build_chartjs_bar_config(
        labels=labels,
        datasets=datasets,
        y_title=y_title,
        x_title=x_title,
        title=title,
        horizontal=horizontal,
        stacked=stacked,
        legend=legend,
        extra_options=extra_options,
    )
    return config, dark_colors[:len(datasets)], light_colors[:len(datasets)]
