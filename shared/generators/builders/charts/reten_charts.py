from __future__ import annotations
from pathlib import Path
import pandas as pd
from ...models import EmbeddedChart

_SEGMENT_COLORS = {
    "low": "#16A34A",
    "medium": "#D97706",
    "high": "#EA580C",
    "critical": "#DC2626",
}


def build(case_id: str) -> list[EmbeddedChart]:
    csv_path = Path(__file__).parents[4] / "cases" / case_id / "outputs" / "churn_scores.csv"
    if not csv_path.exists():
        return []

    try:
        import plotly.graph_objects as go
    except ImportError:
        return []

    df = pd.read_csv(csv_path)
    charts = []

    segment_col = "risk_segment" if "risk_segment" in df.columns else None
    if segment_col:
        counts = df[segment_col].value_counts()
        labels = list(counts.index)
        values = list(counts.values)
        colors = [_SEGMENT_COLORS.get(l.lower(), "#9CA3AF") for l in labels]
        fig_donut = go.Figure(go.Pie(
            labels=labels,
            values=values,
            hole=0.55,
            marker_colors=colors,
            textinfo="label+percent",
        ))
        fig_donut.update_layout(
            height=280,
            margin=dict(l=0, r=0, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(family="-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif", size=12),
            showlegend=False,
        )
        charts.append(EmbeddedChart(
            chart_id="reten-segment-donut",
            title="Distribuição por Segmento de Risco",
            html_div=fig_donut.to_html(full_html=False, include_plotlyjs=False, div_id="reten-segment-donut"),
            caption=None,
        ))

    score_col = "churn_score" if "churn_score" in df.columns else None
    if score_col:
        fig_hist = go.Figure(go.Histogram(
            x=df[score_col],
            nbinsx=20,
            marker_color="#0F4C81",
            marker_line_color="#EBF2FB",
            marker_line_width=1,
        ))
        fig_hist.update_layout(
            height=220,
            margin=dict(l=0, r=0, t=10, b=10),
            xaxis=dict(title="Score de Churn (0–1)", tickformat=".1f"),
            yaxis=dict(title="Clientes"),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif", size=12),
        )
        charts.append(EmbeddedChart(
            chart_id="reten-score-hist",
            title="Distribuição do Score de Churn",
            html_div=fig_hist.to_html(full_html=False, include_plotlyjs=False, div_id="reten-score-hist"),
            caption="Scores próximos de 1 indicam alto risco de abandono.",
        ))

    return charts
