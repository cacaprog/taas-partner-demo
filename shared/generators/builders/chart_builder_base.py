from __future__ import annotations
from typing import Any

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
