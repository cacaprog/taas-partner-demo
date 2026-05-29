from __future__ import annotations
from pathlib import Path
import pandas as pd
from ...models import EmbeddedChart

_PALETTE = ["#0F4C81", "#2E7DC1", "#6BAED6", "#BDD7EE", "#DDEEFF"]


def build(case_id: str) -> list[EmbeddedChart]:
    csv_path = Path(__file__).parents[4] / "cases" / case_id / "outputs" / "segments_score_file.csv"
    if not csv_path.exists():
        return []

    try:
        import plotly.graph_objects as go
    except ImportError:
        return []

    df = pd.read_csv(csv_path)
    if df.empty:
        return []

    segment_col = next((c for c in df.columns if "segment" in c.lower() or "rfm" in c.lower()), None)
    ltv12_col = next((c for c in df.columns if "ltv_12" in c.lower()), None)
    ltv24_col = next((c for c in df.columns if "ltv_24" in c.lower()), None)

    charts = []

    if segment_col:
        seg_counts = df[segment_col].value_counts()
        fig = go.Figure(go.Bar(
            x=seg_counts.index.tolist(),
            y=seg_counts.values.tolist(),
            marker_color=_PALETTE[:len(seg_counts)],
        ))
        fig.update_layout(
            height=260,
            margin=dict(l=0, r=0, t=10, b=60),
            yaxis=dict(title="Clientes"),
            xaxis=dict(tickangle=-30),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif", size=12),
        )
        charts.append(EmbeddedChart(
            chart_id="expan001-segment-bar",
            title="Clientes por Segmento RFM",
            html_div=fig.to_html(full_html=False, include_plotlyjs=False, div_id="expan001-segment-bar"),
            caption=None,
        ))

    if segment_col and ltv12_col and ltv24_col:
        agg = df.groupby(segment_col)[[ltv12_col, ltv24_col]].mean().reset_index()
        fig_ltv = go.Figure([
            go.Bar(name="LTV 12m", x=agg[segment_col].tolist(), y=agg[ltv12_col].tolist(), marker_color="#0F4C81"),
            go.Bar(name="LTV 24m", x=agg[segment_col].tolist(), y=agg[ltv24_col].tolist(), marker_color="#6BAED6"),
        ])
        fig_ltv.update_layout(
            barmode="group",
            height=280,
            margin=dict(l=0, r=0, t=10, b=60),
            yaxis=dict(title="LTV Médio Projetado (R$)"),
            xaxis=dict(tickangle=-30),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif", size=12),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        charts.append(EmbeddedChart(
            chart_id="expan001-ltv-bar",
            title="LTV Projetado por Segmento (12m vs. 24m)",
            html_div=fig_ltv.to_html(full_html=False, include_plotlyjs=False, div_id="expan001-ltv-bar"),
            caption=None,
        ))

    return charts
