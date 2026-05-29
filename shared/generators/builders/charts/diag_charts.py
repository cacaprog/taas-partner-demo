from __future__ import annotations
from ...models import EmbeddedChart
from ...readers.qa_readers import read_scorecard_json

_COLORS = {"OK": "#16A34A", "RISCO": "#D97706", "BLOQUEIO": "#DC2626"}


def build(case_id: str) -> list[EmbeddedChart]:
    scorecard = read_scorecard_json(case_id)
    if not scorecard:
        return []

    sources = scorecard.get("sources", [])
    if not sources:
        return []

    try:
        import plotly.graph_objects as go
    except ImportError:
        return []

    names = [s.get("name", f"Fonte {i+1}") for i, s in enumerate(sources)]
    scores = [float(s.get("quality_score", s.get("score", 0.5))) for s in sources]
    verdicts = [s.get("verdict", "OK") for s in sources]
    colors = [_COLORS.get(v.upper(), "#6B7280") for v in verdicts]

    fig = go.Figure(go.Bar(
        x=scores,
        y=names,
        orientation="h",
        marker_color=colors,
        text=[f"{s:.0%}" for s in scores],
        textposition="outside",
    ))
    fig.update_layout(
        height=max(180, len(names) * 50),
        margin=dict(l=0, r=40, t=10, b=10),
        xaxis=dict(range=[0, 1.1], tickformat=".0%", showgrid=False),
        yaxis=dict(automargin=True),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif", size=12),
        showlegend=False,
    )

    return [EmbeddedChart(
        chart_id="diag-quality-bar",
        title="Qualidade por Fonte de Dados",
        html_div=fig.to_html(full_html=False, include_plotlyjs=False, div_id="diag-quality-bar"),
        caption=None,
    )]
