from __future__ import annotations
from pathlib import Path
import json
import pandas as pd
from ...models import EmbeddedChart
from ..chart_builder_base import (
    build_chartjs_doughnut_config,
    build_chartjs_line_config,
    validate_palette_parity,
)
from ...readers.parquet_reader import read_churn_history
from ...theme_palette import DARK_PALETTE, LIGHT_PALETTE

_TIER_LABELS = ["Hot", "Warm", "Nurture", "Suppress"]


def _load_tier_counts(case_id: str) -> dict[str, int]:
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
            dark_tiers = DARK_PALETTE["risk_tiers"]
            light_tiers = LIGHT_PALETTE["risk_tiers"]
            labels: list[str] = []
            values: list[float] = []
            dark_colors: list[str] = []
            light_colors: list[str] = []
            for i, label in enumerate(_TIER_LABELS):
                key = label.lower()
                if key in tier_counts:
                    labels.append(label)
                    values.append(float(tier_counts[key]))
                    dark_colors.append(dark_tiers[i] if i < len(dark_tiers) else dark_tiers[-1])
                    light_colors.append(light_tiers[i] if i < len(light_tiers) else light_tiers[-1])

            if not labels:
                for i, (k, v) in enumerate(tier_counts.items()):
                    labels.append(k)
                    values.append(float(v))
                    dark_colors.append(dark_tiers[i % len(dark_tiers)])
                    light_colors.append(light_tiers[i % len(light_tiers)])

            if labels:
                config = build_chartjs_doughnut_config(
                    labels=labels,
                    data=values,
                    colors=dark_colors,
                )
                doughnut_chart = EmbeddedChart(
                    chart_id="aquis001-tiers",
                    title="Lead Distribution by Priority Tier",
                    config=config,
                    caption=None,
                    dark_colors=dark_colors,
                    light_colors=light_colors,
                )
                validate_palette_parity(doughnut_chart)
                charts.append(doughnut_chart)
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

        dark_tiers = DARK_PALETTE["risk_tiers"]
        light_tiers = LIGHT_PALETTE["risk_tiers"]

        datasets = [
            {
                "label": "Hot",
                "data": hot_data,
                "borderColor": dark_tiers[0],
                "backgroundColor": dark_tiers[0].replace("#", "rgba(").rstrip(")") if False else f"rgba({int(dark_tiers[0][1:3],16)},{int(dark_tiers[0][3:5],16)},{int(dark_tiers[0][5:7],16)},0.25)",
                "tension": 0.3,
                "fill": True,
                "pointRadius": 2,
            },
            {
                "label": "Warm",
                "data": warm_data,
                "borderColor": DARK_PALETTE["trend_secondary"],
                "backgroundColor": f"rgba({int(DARK_PALETTE['trend_secondary'][1:3],16)},{int(DARK_PALETTE['trend_secondary'][3:5],16)},{int(DARK_PALETTE['trend_secondary'][5:7],16)},0.18)",
                "tension": 0.3,
                "fill": True,
                "pointRadius": 2,
            },
            {
                "label": "Conversion Rate (%)",
                "data": conv_data,
                "borderColor": DARK_PALETTE["trend_primary"],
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
                    "grid": {"color": DARK_PALETTE["grid_color"]},
                    "ticks": {"color": DARK_PALETTE["tick_color"]},
                },
                "y": {
                    "grid": {"color": DARK_PALETTE["grid_color"]},
                    "ticks": {"color": DARK_PALETTE["tick_color"]},
                    "position": "left",
                    "stacked": True,
                },
                "y2": {
                    "grid": {"display": False},
                    "ticks": {"color": DARK_PALETTE["tick_color"]},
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
        pipeline_chart = EmbeddedChart(
            chart_id="aquis001-pipeline",
            title="Pipeline Evolution Over Time",
            config=config,
            caption=None,
            dark_colors=[dark_tiers[0], DARK_PALETTE["trend_secondary"], DARK_PALETTE["trend_primary"]],
            light_colors=[light_tiers[0], LIGHT_PALETTE["trend_secondary"], LIGHT_PALETTE["trend_primary"]],
        )
        validate_palette_parity(pipeline_chart)
        charts.append(pipeline_chart)
    except Exception:
        pass

    return charts
