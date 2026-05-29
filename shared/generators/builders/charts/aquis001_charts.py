from __future__ import annotations
from pathlib import Path
import json
import pandas as pd
from ...models import EmbeddedChart
from ..chart_builder_base import (
    build_chartjs_doughnut_config,
    build_chartjs_line_config,
)
from ...readers.parquet_reader import read_churn_history

_TIER_LABELS = ["Hot", "Warm", "Nurture", "Suppress"]
_TIER_COLORS = ["#e05252", "#d4a847", "#6b9fd4", "#5a5a5a"]


def _load_tier_counts(case_id: str) -> dict[str, int]:
    """Return tier -> count mapping from churn_scores.csv or metrics.json."""
    csv_path = Path(__file__).parents[4] / "cases" / case_id / "outputs" / "churn_scores.csv"
    if csv_path.exists():
        try:
            df = pd.read_csv(csv_path)
            tier_col = next(
                (c for c in df.columns if "tier" in c.lower() or "priority" in c.lower()), None
            )
            if tier_col:
                counts = df[tier_col].value_counts()
                return {str(k): int(v) for k, v in counts.items()}
        except Exception:
            pass

    # Fall back to metrics.json
    metrics_path = Path(__file__).parents[4] / "cases" / case_id / "qa" / "metrics.json"
    if metrics_path.exists():
        try:
            with metrics_path.open() as fh:
                data = json.load(fh)
            tier_data: dict[str, int] = {}
            for key in ("hot", "warm", "nurture", "suppress"):
                val = data.get(key) or data.get(f"{key}_count")
                if val is not None:
                    tier_data[key] = int(val)
            if tier_data:
                return tier_data
        except Exception:
            pass

    return {}


def build(case_id: str) -> list[EmbeddedChart]:
    charts: list[EmbeddedChart] = []

    # ── a) Lead count doughnut ─────────────────────────────────────────────────
    try:
        tier_counts = _load_tier_counts(case_id)
        if tier_counts:
            labels: list[str] = []
            values: list[float] = []
            colors: list[str] = []
            for label, color in zip(_TIER_LABELS, _TIER_COLORS):
                key = label.lower()
                if key in tier_counts:
                    labels.append(label)
                    values.append(float(tier_counts[key]))
                    colors.append(color)

            if not labels:
                # use whatever keys exist
                for k, v in tier_counts.items():
                    labels.append(k)
                    values.append(float(v))
                    colors.append("#6b9fd4")

            if labels:
                config = build_chartjs_doughnut_config(
                    labels=labels,
                    data=values,
                    colors=colors,
                )
                charts.append(EmbeddedChart(
                    chart_id="aquis001-tiers",
                    title="Lead Distribution by Priority Tier",
                    config=config,
                    caption=None,
                ))
    except Exception:
        pass

    # ── b) Pipeline evolution (stacked area using line + fill) ────────────────
    try:
        trend = read_churn_history(case_id)
        if not trend:
            return charts

        x_labels = [tp["period_label"] for tp in trend]
        hot_data  = [tp["value"] for tp in trend]
        warm_data = [
            tp["secondary_value"] if tp["secondary_value"] is not None else 0
            for tp in trend
        ]
        conv_data = [
            round(h / (h + w) * 100, 1) if (h + w) > 0 else 0
            for h, w in zip(hot_data, warm_data)
        ]

        datasets = [
            {
                "label": "Hot",
                "data": hot_data,
                "borderColor": "#e05252",
                "backgroundColor": "rgba(224,82,82,0.25)",
                "tension": 0.3,
                "fill": True,
                "pointRadius": 2,
            },
            {
                "label": "Warm",
                "data": warm_data,
                "borderColor": "#d4a847",
                "backgroundColor": "rgba(212,168,71,0.18)",
                "tension": 0.3,
                "fill": True,
                "pointRadius": 2,
            },
            {
                "label": "Conversion Rate (%)",
                "data": conv_data,
                "borderColor": "#6b9fd4",
                "backgroundColor": "transparent",
                "tension": 0.3,
                "fill": False,
                "borderDash": [4, 4],
                "pointRadius": 2,
                "yAxisID": "y2",
            },
        ]

        extra_options = {
            "scales": {
                "x": {
                    "grid": {"color": "rgba(255,255,255,0.06)"},
                    "ticks": {"color": "#5a5a5a"},
                },
                "y": {
                    "grid": {"color": "rgba(255,255,255,0.06)"},
                    "ticks": {"color": "#5a5a5a"},
                    "position": "left",
                    "stacked": True,
                },
                "y2": {
                    "grid": {"display": False},
                    "ticks": {"color": "#5a5a5a"},
                    "position": "right",
                    "min": 0,
                    "max": 100,
                },
            }
        }

        config = build_chartjs_line_config(
            labels=x_labels,
            datasets=datasets,
            legend=True,
            extra_options=extra_options,
        )
        charts.append(EmbeddedChart(
            chart_id="aquis001-pipeline",
            title="Pipeline Evolution Over Time",
            config=config,
            caption=None,
        ))
    except Exception:
        pass

    return charts
