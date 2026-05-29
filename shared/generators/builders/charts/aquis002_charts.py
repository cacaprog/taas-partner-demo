from __future__ import annotations
from pathlib import Path
import pandas as pd
from ...models import EmbeddedChart

_PALETTE = ["#0F4C81", "#2E7DC1", "#6BAED6", "#BDD7EE"]


def build(case_id: str) -> list[EmbeddedChart]:
    csv_path = Path(__file__).parents[4] / "cases" / case_id / "outputs" / "channel_ranking.csv"
    if not csv_path.exists():
        return []

    try:
        import plotly.graph_objects as go
    except ImportError:
        return []

    df = pd.read_csv(csv_path)
    if df.empty:
        return []

    channel_col = next((c for c in df.columns if "channel" in c.lower() or "canal" in c.lower()), None)
    ltv_cols = [c for c in df.columns if "ltv" in c.lower() and any(d in c for d in ["30", "90", "180", "365"])]

    charts = []

    if channel_col and ltv_cols:
        df_sorted = df.sort_values(ltv_cols[-1], ascending=False).head(6)
        periods = ["D30", "D90", "D180", "D365"]
        traces = []
        for i, (col, period) in enumerate(zip(ltv_cols[:4], periods)):
            traces.append(go.Bar(
                name=period,
                x=df_sorted[channel_col].tolist(),
                y=df_sorted[col].tolist(),
                marker_color=_PALETTE[i % len(_PALETTE)],
            ))
        fig = go.Figure(data=traces)
        fig.update_layout(
            barmode="group",
            height=300,
            margin=dict(l=0, r=0, t=10, b=60),
            yaxis=dict(title="LTV Médio (R$)"),
            xaxis=dict(tickangle=-30),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif", size=12),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        charts.append(EmbeddedChart(
            chart_id="aquis002-ltv-bar",
            title="LTV por Canal (D30 / D90 / D180 / D365)",
            html_div=fig.to_html(full_html=False, include_plotlyjs=False, div_id="aquis002-ltv-bar"),
            caption=None,
        ))

    payback_col = next((c for c in df.columns if "payback" in c.lower()), None)
    if channel_col and payback_col:
        df_pb = df.dropna(subset=[payback_col]).sort_values(payback_col)
        fig_pb = go.Figure(go.Bar(
            x=df_pb[payback_col].tolist(),
            y=df_pb[channel_col].tolist(),
            orientation="h",
            marker_color="#0F4C81",
            text=[f"{v:.0f} dias" for v in df_pb[payback_col].tolist()],
            textposition="outside",
        ))
        fig_pb.update_layout(
            height=max(160, len(df_pb) * 40),
            margin=dict(l=0, r=60, t=10, b=10),
            xaxis=dict(title="Payback (dias)"),
            yaxis=dict(automargin=True),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif", size=12),
        )
        charts.append(EmbeddedChart(
            chart_id="aquis002-payback-bar",
            title="Payback por Canal de Aquisição",
            html_div=fig_pb.to_html(full_html=False, include_plotlyjs=False, div_id="aquis002-payback-bar"),
            caption="Menos dias = canal mais eficiente.",
        ))

    return charts
