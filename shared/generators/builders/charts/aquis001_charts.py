from __future__ import annotations
from pathlib import Path
import pandas as pd
from ...models import EmbeddedChart

_TIER_COLORS = {"hot": "#DC2626", "warm": "#D97706", "nurture": "#0F4C81", "suppress": "#9CA3AF"}


def build(case_id: str) -> list[EmbeddedChart]:
    csv_path = Path(__file__).parents[4] / "cases" / case_id / "outputs" / "lead_scores.csv"
    if not csv_path.exists():
        return []

    try:
        import plotly.graph_objects as go
    except ImportError:
        return []

    df = pd.read_csv(csv_path)
    tier_col = next((c for c in df.columns if "tier" in c.lower() or "priority" in c.lower()), None)
    if not tier_col:
        return []

    counts = df[tier_col].value_counts()
    labels = list(counts.index)
    values = list(counts.values)
    colors = [_TIER_COLORS.get(l.lower(), "#9CA3AF") for l in labels]

    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.55,
        marker_colors=colors,
        textinfo="label+percent",
    ))
    fig.update_layout(
        height=280,
        margin=dict(l=0, r=0, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif", size=12),
        showlegend=False,
    )
    return [EmbeddedChart(
        chart_id="aquis001-tier-donut",
        title="Distribuição de Leads por Tier de Prioridade",
        html_div=fig.to_html(full_html=False, include_plotlyjs=False, div_id="aquis001-tier-donut"),
        caption=None,
    )]
