from __future__ import annotations
from pathlib import Path
import pandas as pd
from ...models import EmbeddedChart
from ..chart_builder_base import (
    build_chartjs_bar_config,
    build_chartjs_line_config,
    SERIES_COLORS,
)


def _find_csv(case_id: str) -> pd.DataFrame | None:
    """Try segments_score_file.csv, then channel_ranking.csv."""
    for fname in ("segments_score_file.csv", "channel_ranking.csv"):
        path = Path(__file__).parents[4] / "cases" / case_id / "outputs" / fname
        if path.exists():
            try:
                df = pd.read_csv(path)
                if not df.empty:
                    return df
            except Exception:
                pass
    return None


def build(case_id: str) -> list[EmbeddedChart]:
    charts: list[EmbeddedChart] = []

    df = _find_csv(case_id)
    if df is None:
        return charts

    segment_col = next(
        (c for c in df.columns if "segment" in c.lower() or "rfm" in c.lower()), None
    )
    count_col   = next((c for c in df.columns if c.lower() == "customer_count"), None)
    ltv12_col   = next((c for c in df.columns if "ltv_12" in c.lower()), None)
    ltv24_col   = next((c for c in df.columns if "ltv_24" in c.lower()), None)

    # ── a) RFM segment bar — customer count (left Y) + LTV 12m (right Y) ─────
    if segment_col:
        try:
            if count_col:
                # pre-aggregated file
                agg = df[[segment_col, count_col]].copy()
                agg.columns = ["segment", "count"]
                if ltv12_col:
                    agg["ltv12"] = df[ltv12_col].values
            else:
                # row-level file — aggregate
                if ltv12_col:
                    agg = (
                        df.groupby(segment_col)
                        .agg(count=(segment_col, "count"), ltv12=(ltv12_col, "mean"))
                        .reset_index()
                        .rename(columns={segment_col: "segment"})
                    )
                else:
                    counts_s = df[segment_col].value_counts().reset_index()
                    counts_s.columns = ["segment", "count"]
                    agg = counts_s
                    ltv12_col = None

            labels = agg["segment"].tolist()
            count_data = agg["count"].tolist()

            datasets = [{
                "label": "Customer Count",
                "data": count_data,
                "backgroundColor": SERIES_COLORS[0],
                "borderWidth": 0,
            }]

            extra_options: dict | None = None
            if ltv12_col and "ltv12" in agg.columns:
                ltv12_data = agg["ltv12"].round(2).tolist()
                datasets.append({
                    "label": "Avg LTV 12m",
                    "data": ltv12_data,
                    "backgroundColor": SERIES_COLORS[2],
                    "borderWidth": 0,
                    "yAxisID": "y2",
                })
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

            config = build_chartjs_bar_config(
                labels=labels,
                datasets=datasets,
                stacked=False,
                legend=bool(len(datasets) > 1),
                extra_options=extra_options,
            )
            charts.append(EmbeddedChart(
                chart_id="expan001-segments",
                title="RFM Segment Distribution",
                config=config,
                caption=None,
            ))
        except Exception:
            pass

    # ── b) Pareto chart ────────────────────────────────────────────────────────
    if segment_col and ltv12_col:
        try:
            if ltv12_col in df.columns:
                # aggregate total revenue per segment
                rev_agg = (
                    df.groupby(segment_col)[ltv12_col]
                    .sum()
                    .reset_index()
                    .rename(columns={segment_col: "segment", ltv12_col: "revenue"})
                    .sort_values("revenue", ascending=False)
                )
                total = rev_agg["revenue"].sum()
                if total > 0:
                    seg_labels = rev_agg["segment"].tolist()
                    cum_pct = (rev_agg["revenue"].cumsum() / total * 100).round(1).tolist()
                    n = len(seg_labels)
                    diag = [round(100 * (i + 1) / n, 1) for i in range(n)]

                    pareto_datasets = [
                        {
                            "label": "Cumulative Revenue %",
                            "data": cum_pct,
                            "borderColor": SERIES_COLORS[0],
                            "backgroundColor": "transparent",
                            "tension": 0.3,
                            "fill": False,
                            "pointRadius": 3,
                        },
                        {
                            "label": "45° Reference",
                            "data": diag,
                            "borderColor": "#5a5a5a",
                            "backgroundColor": "transparent",
                            "tension": 0,
                            "fill": False,
                            "borderDash": [4, 4],
                            "pointRadius": 0,
                        },
                    ]
                    config_pareto = build_chartjs_line_config(
                        labels=seg_labels,
                        datasets=pareto_datasets,
                        legend=True,
                    )
                    charts.append(EmbeddedChart(
                        chart_id="expan001-pareto",
                        title="Pareto: Revenue Concentration by Segment",
                        config=config_pareto,
                        caption="Curve above the diagonal means top segments drive disproportionate revenue.",
                    ))
        except Exception:
            pass

    # ── c) LTV projection grouped bar (12m vs 24m) ────────────────────────────
    if segment_col and ltv12_col and ltv24_col:
        try:
            agg_ltv = (
                df.groupby(segment_col)[[ltv12_col, ltv24_col]]
                .mean()
                .reset_index()
            )
            if not agg_ltv.empty:
                seg_labels = agg_ltv[segment_col].tolist()
                ltv12_data = agg_ltv[ltv12_col].round(2).tolist()
                ltv24_data = agg_ltv[ltv24_col].round(2).tolist()

                ltv_datasets = [
                    {
                        "label": "LTV 12m",
                        "data": ltv12_data,
                        "backgroundColor": SERIES_COLORS[0],
                        "borderWidth": 0,
                    },
                    {
                        "label": "LTV 24m",
                        "data": ltv24_data,
                        "backgroundColor": SERIES_COLORS[2],
                        "borderWidth": 0,
                    },
                ]
                config_ltv = build_chartjs_bar_config(
                    labels=seg_labels,
                    datasets=ltv_datasets,
                    legend=True,
                )
                charts.append(EmbeddedChart(
                    chart_id="expan001-ltv",
                    title="Projected LTV by Segment (12m vs 24m)",
                    config=config_ltv,
                    caption=None,
                ))
        except Exception:
            pass

    return charts
