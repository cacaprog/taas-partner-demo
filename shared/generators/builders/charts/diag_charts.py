from __future__ import annotations
from ...models import EmbeddedChart
from ...readers.qa_readers import read_scorecard_full_json
from ..chart_builder_base import build_chartjs_bar_config, validate_palette_parity
from ...theme_palette import DARK_PALETTE, LIGHT_PALETTE


def build(case_id: str) -> list[EmbeddedChart]:
    scorecard = read_scorecard_full_json(case_id)
    if not scorecard:
        return []
    sources = scorecard.get("sources", [])
    if not sources:
        return []

    # scorecard_full.json uses source_name and composite_score (0-100 scale)
    names = [s.get("source_name", s.get("name", f"Fonte {i+1}")) for i, s in enumerate(sources)]
    raw = [float(s.get("composite_score", s.get("quality_score", s.get("score", 50)))) for s in sources]
    scores = [v / 100 if v > 1 else v for v in raw]

    dark_tiers = DARK_PALETTE["risk_tiers"]
    light_tiers = LIGHT_PALETTE["risk_tiers"]

    def _dark_color(v: float) -> str:
        if v >= 0.75:
            return dark_tiers[3]   # low risk = success/green
        if v >= 0.5:
            return dark_tiers[2]   # medium
        return dark_tiers[0]       # critical = danger/red

    def _light_color(v: float) -> str:
        if v >= 0.75:
            return light_tiers[3]
        if v >= 0.5:
            return light_tiers[2]
        return light_tiers[0]

    dark_colors = [_dark_color(s) for s in scores]
    light_colors = [_light_color(s) for s in scores]

    # One dataset per source so theme colors map to dataset indices
    datasets = [
        {
            "label": name,
            "data": [score if i == j else 0 for j in range(len(names))],
            "backgroundColor": dc,
            "borderWidth": 0,
        }
        for i, (name, score, dc) in enumerate(zip(names, scores, dark_colors))
    ]

    config = build_chartjs_bar_config(
        labels=names,
        datasets=datasets,
        horizontal=True,
        stacked=True,
        legend=False,
        y_title="Fonte",
        x_title="Score (0–1)",
    )
    chart = EmbeddedChart(
        chart_id="diag-quality-bar",
        title="Qualidade por Fonte de Dados",
        config=config,
        caption=None,
        dark_colors=dark_colors,
        light_colors=light_colors,
    )
    validate_palette_parity(chart)
    return [chart]
