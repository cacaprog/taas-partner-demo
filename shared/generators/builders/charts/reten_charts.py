from __future__ import annotations
from pathlib import Path
import math
import pandas as pd
from ...models import EmbeddedChart
from ..chart_builder_base import (
    build_chartjs_bar_config,
    build_chartjs_line_config,
    validate_palette_parity,
)
from ...readers.parquet_reader import read_churn_history
from ...theme_palette import DARK_PALETTE, LIGHT_PALETTE

_SEGMENT_ORDER = ["critical", "high", "medium", "low"]


def build(case_id: str) -> list[EmbeddedChart]:
    csv_path = Path(__file__).parents[4] / "cases" / case_id / "outputs" / "churn_scores.csv"
    charts: list[EmbeddedChart] = []

    # ── a) Risk distribution horizontal bar ───────────────────────────────────
    if csv_path.exists():
        try:
            df = pd.read_csv(csv_path)
            seg_col = "risk_segment" if "risk_segment" in df.columns else None
            score_col = "churn_score" if "churn_score" in df.columns else None

            if seg_col:
                counts = df[seg_col].value_counts()
                labels = [s for s in _SEGMENT_ORDER if s in counts.index]
                values = [int(counts[s]) for s in labels]
                dark_tier_colors = DARK_PALETTE["risk_tiers"]
                light_tier_colors = LIGHT_PALETTE["risk_tiers"]

                # One dataset per tier so theme system can address each by index
                datasets = []
                dark_colors: list[str] = []
                for i, (label, value) in enumerate(zip(labels, values)):
                    tier_idx = _SEGMENT_ORDER.index(label)
                    dc = dark_tier_colors[tier_idx]
                    data = [0] * len(labels)
                    data[i] = value
                    datasets.append({
                        "label": label,
                        "data": data,
                        "backgroundColor": dc,
                        "borderWidth": 0,
                    })
                    dark_colors.append(dc)

                light_colors = [light_tier_colors[_SEGMENT_ORDER.index(l)] for l in labels]

                config = build_chartjs_bar_config(
                    labels=labels,
                    datasets=datasets,
                    horizontal=True,
                    stacked=True,
                    legend=False,
                )
                chart = EmbeddedChart(
                    chart_id="reten-risk-dist",
                    title="Risk Segment Distribution",
                    config=config,
                    caption=None,
                    dark_colors=dark_colors,
                    light_colors=light_colors,
                )
                validate_palette_parity(chart)
                charts.append(chart)

            # ── b) Score distribution histogram ───────────────────────────────
            if score_col:
                bins = 10
                bin_edges = [i / bins for i in range(bins + 1)]
                bin_labels = [f"{bin_edges[i]:.1f}–{bin_edges[i+1]:.1f}" for i in range(bins)]
                bin_counts = [0] * bins
                for score in df[score_col].dropna():
                    idx = min(int(math.floor(score * bins)), bins - 1)
                    bin_counts[idx] += 1
                config_hist = build_chartjs_bar_config(
                    labels=bin_labels,
                    datasets=[{
                        "label": "Customers",
                        "data": bin_counts,
                        "backgroundColor": DARK_PALETTE["trend_primary"],
                        "borderWidth": 0,
                    }],
                )
                hist_chart = EmbeddedChart(
                    chart_id="reten-score-hist",
                    title="Churn Score Distribution",
                    config=config_hist,
                    caption="Scores near 1 indicate high churn risk.",
                    dark_colors=[DARK_PALETTE["trend_primary"]],
                    light_colors=[LIGHT_PALETTE["trend_primary"]],
                )
                validate_palette_parity(hist_chart)
                charts.append(hist_chart)
        except Exception:
            pass

    # ── c) Churn trend line (dual Y) ──────────────────────────────────────────
    try:
        trend = read_churn_history(case_id)
        if trend:
            x_labels = [tp["period_label"] for tp in trend]
            pct_data = [tp["value"] for tp in trend]
            mrr_data = [tp["secondary_value"] if tp["secondary_value"] is not None else 0 for tp in trend]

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
                    },
                    "y2": {
                        "grid": {"display": False},
                        "ticks": {"color": DARK_PALETTE["tick_color"]},
                        "position": "right",
                    },
                }
            }

            datasets = [
                {
                    "label": "% At Risk",
                    "data": pct_data,
                    "yAxisID": "y",
                    "borderColor": DARK_PALETTE["trend_primary"],
                    "backgroundColor": "transparent",
                    "tension": 0.3,
                    "fill": False,
                    "pointRadius": 3,
                },
                {
                    "label": "MRR at Risk",
                    "data": mrr_data,
                    "yAxisID": "y2",
                    "borderColor": DARK_PALETTE["trend_secondary"],
                    "backgroundColor": "transparent",
                    "tension": 0.3,
                    "borderDash": [4, 4],
                    "fill": False,
                    "pointRadius": 3,
                },
            ]

            config_trend = build_chartjs_line_config(
                labels=x_labels,
                datasets=datasets,
                legend=True,
                extra_options=extra_options,
            )
            trend_chart = EmbeddedChart(
                chart_id="reten-trend",
                title="Churn Trend Over Time",
                config=config_trend,
                caption=None,
                dark_colors=[DARK_PALETTE["trend_primary"], DARK_PALETTE["trend_secondary"]],
                light_colors=[LIGHT_PALETTE["trend_primary"], LIGHT_PALETTE["trend_secondary"]],
            )
            validate_palette_parity(trend_chart)
            charts.append(trend_chart)
    except Exception:
        pass

    return charts
