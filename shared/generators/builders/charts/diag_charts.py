from __future__ import annotations
from ...models import EmbeddedChart
from ...readers.qa_readers import read_scorecard_json
from ..chart_builder_base import build_chartjs_bar_config, DARK_PALETTE


def build(case_id: str) -> list[EmbeddedChart]:
    scorecard = read_scorecard_json(case_id)
    if not scorecard:
        return []
    sources = scorecard.get("sources", [])
    if not sources:
        return []

    names = [s.get("name", f"Fonte {i+1}") for i, s in enumerate(sources)]
    scores = [float(s.get("quality_score", s.get("score", 0.5))) for s in sources]

    def _color(v: float) -> str:
        if v >= 0.75:
            return DARK_PALETTE["risk_low"]
        if v >= 0.5:
            return DARK_PALETTE["risk_medium"]
        return DARK_PALETTE["risk_critical"]

    colors = [_color(s) for s in scores]
    config = build_chartjs_bar_config(
        labels=names,
        datasets=[{
            "label": "Score de Qualidade",
            "data": scores,
            "backgroundColor": colors,
            "borderWidth": 0,
        }],
        horizontal=True,
        y_title="Fonte",
        x_title="Score (0–1)",
    )
    return [EmbeddedChart(
        chart_id="diag-quality-bar",
        title="Qualidade por Fonte de Dados",
        config=config,
        caption=None,
    )]
