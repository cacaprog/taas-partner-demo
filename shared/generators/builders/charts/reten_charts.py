from __future__ import annotations
from pathlib import Path
import math
import pandas as pd
from ...models import EmbeddedChart
from ..chart_builder_base import (
    build_chartjs_bar_config,
    build_chartjs_line_config,
)
from ...readers.parquet_reader import read_churn_history

_RISK_COLORS = {
    "critical": "#e05252",
    "high":     "#e09252",
    "medium":   "#d4c45a",
    "low":      "#7db87d",
}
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
                # keep canonical order
                labels = [s for s in _SEGMENT_ORDER if s in counts.index]
                values = [int(counts[s]) for s in labels]
                colors = [_RISK_COLORS[s] for s in labels]
                config = build_chartjs_bar_config(
                    labels=labels,
                    datasets=[{
                        "label": "Customers",
                        "data": values,
                        "backgroundColor": colors,
                        "borderWidth": 0,
                    }],
                    horizontal=True,
                )
                charts.append(EmbeddedChart(
                    chart_id="reten-risk-dist",
                    title="Risk Segment Distribution",
                    config=config,
                    caption=None,
                ))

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
                        "backgroundColor": "#6b9fd4",
                        "borderWidth": 0,
                    }],
                )
                charts.append(EmbeddedChart(
                    chart_id="reten-score-hist",
                    title="Churn Score Distribution",
                    config=config_hist,
                    caption="Scores near 1 indicate high churn risk.",
                ))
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
                        "grid": {"color": "rgba(255,255,255,0.06)"},
                        "ticks": {"color": "#5a5a5a"},
                    },
                    "y": {
                        "grid": {"color": "rgba(255,255,255,0.06)"},
                        "ticks": {"color": "#5a5a5a"},
                        "position": "left",
                    },
                    "y2": {
                        "grid": {"display": False},
                        "ticks": {"color": "#5a5a5a"},
                        "position": "right",
                    },
                }
            }

            datasets = [
                {
                    "label": "% At Risk",
                    "data": pct_data,
                    "yAxisID": "y",
                    "borderColor": "#6b9fd4",
                    "backgroundColor": "transparent",
                    "tension": 0.3,
                    "fill": False,
                    "pointRadius": 3,
                },
                {
                    "label": "MRR at Risk",
                    "data": mrr_data,
                    "yAxisID": "y2",
                    "borderColor": "#d4a847",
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
            charts.append(EmbeddedChart(
                chart_id="reten-trend",
                title="Churn Trend Over Time",
                config=config_trend,
                caption=None,
            ))
    except Exception:
        pass

    return charts
