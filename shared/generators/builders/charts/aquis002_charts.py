from __future__ import annotations
from pathlib import Path
import pandas as pd
from ...models import EmbeddedChart
from ..chart_builder_base import (
    build_chartjs_bar_config,
    build_chartjs_line_config,
    validate_palette_parity,
)
from ...readers.parquet_reader import read_cohort_by_channel
from ...theme_palette import DARK_PALETTE, LIGHT_PALETTE

_LTV_PERIODS = [("ltv_d30", "D30"), ("ltv_d90", "D90"), ("ltv_d180", "D180"), ("ltv_d365", "D365")]


def build(case_id: str) -> list[EmbeddedChart]:
    charts: list[EmbeddedChart] = []
    csv_path = Path(__file__).parents[4] / "cases" / case_id / "outputs" / "channel_ranking.csv"

    # ── a) LTV by channel grouped bar ─────────────────────────────────────────
    channels: list[str] = []
    ltv_by_period: dict[str, list[float]] = {p: [] for _, p in _LTV_PERIODS}

    if csv_path.exists():
        try:
            df = pd.read_csv(csv_path)
            channel_col = next(
                (c for c in df.columns if "channel" in c.lower() or "canal" in c.lower()), None
            )
            has_ltv_cols = any(
                c for c in df.columns
                if "ltv" in c.lower() and any(d in c for d in ["30", "90", "180", "365"])
            )
            if channel_col and has_ltv_cols:
                ltv_col_map: dict[str, str] = {}
                for col_key, period in _LTV_PERIODS:
                    match = next(
                        (c for c in df.columns if col_key in c.lower()), None
                    )
                    if match:
                        ltv_col_map[period] = match
                if ltv_col_map:
                    df_sorted = df.sort_values(
                        list(ltv_col_map.values())[-1], ascending=False
                    ).head(6)
                    channels = df_sorted[channel_col].tolist()
                    for _, period in _LTV_PERIODS:
                        if period in ltv_col_map:
                            ltv_by_period[period] = df_sorted[ltv_col_map[period]].tolist()
                        else:
                            ltv_by_period[period] = [0] * len(channels)
        except Exception:
            pass

    if not channels:
        try:
            cohorts = read_cohort_by_channel(case_id)
            if cohorts:
                cohorts_sorted = sorted(cohorts, key=lambda c: c["ltv_d365"], reverse=True)[:6]
                channels = [c["channel"] for c in cohorts_sorted]
                ltv_by_period["D30"]  = [c["ltv_d30"]  for c in cohorts_sorted]
                ltv_by_period["D90"]  = [c["ltv_d90"]  for c in cohorts_sorted]
                ltv_by_period["D180"] = [c["ltv_d180"] for c in cohorts_sorted]
                ltv_by_period["D365"] = [c["ltv_d365"] for c in cohorts_sorted]
        except Exception:
            pass

    if channels:
        try:
            dark_ch = DARK_PALETTE["channel_series"]
            light_ch = LIGHT_PALETTE["channel_series"]
            datasets = []
            for i, (_, period) in enumerate(_LTV_PERIODS):
                datasets.append({
                    "label": period,
                    "data": ltv_by_period[period],
                    "backgroundColor": dark_ch[i],
                    "borderWidth": 0,
                })
            config = build_chartjs_bar_config(
                labels=channels,
                datasets=datasets,
                legend=True,
            )
            ltv_chart = EmbeddedChart(
                chart_id="aquis002-ltv-bar",
                title="LTV by Acquisition Channel (D30 / D90 / D180 / D365)",
                config=config,
                caption=None,
                dark_colors=[dark_ch[i] for i in range(len(datasets))],
                light_colors=[light_ch[i] for i in range(len(datasets))],
            )
            validate_palette_parity(ltv_chart)
            charts.append(ltv_chart)
        except Exception:
            pass

    # ── b) Retention curve line ────────────────────────────────────────────────
    try:
        cohorts = read_cohort_by_channel(case_id)
        if cohorts:
            cohorts = cohorts[:6]
            x_labels = [f"M{i}" for i in range(1, 13)]
            dark_ch = DARK_PALETTE["channel_series"]
            light_ch = LIGHT_PALETTE["channel_series"]
            datasets = []
            for i, cohort in enumerate(cohorts):
                curve = cohort["retention_curve"][:12]
                curve = curve + [None] * (12 - len(curve))  # type: ignore[list-item]
                datasets.append({
                    "label": cohort["channel"],
                    "data": curve,
                    "borderColor": dark_ch[i % len(dark_ch)],
                    "backgroundColor": "transparent",
                    "tension": 0.3,
                    "fill": False,
                    "pointRadius": 2,
                })
            config_ret = build_chartjs_line_config(
                labels=x_labels,
                datasets=datasets,
                legend=True,
            )
            ret_chart = EmbeddedChart(
                chart_id="aquis002-retention",
                title="Retention Curve by Channel (M1–M12)",
                config=config_ret,
                caption=None,
                dark_colors=[dark_ch[i % len(dark_ch)] for i in range(len(datasets))],
                light_colors=[light_ch[i % len(light_ch)] for i in range(len(datasets))],
            )
            validate_palette_parity(ret_chart)
            charts.append(ret_chart)
    except Exception:
        pass

    return charts
