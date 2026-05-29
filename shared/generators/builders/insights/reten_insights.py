from __future__ import annotations
from pathlib import Path
import pandas as pd
from ...models import InsightMetric


def build(case_id: str) -> list[InsightMetric]:
    csv_path = Path(__file__).parents[4] / "cases" / case_id / "outputs" / "churn_scores.csv"
    if not csv_path.exists():
        return []

    df = pd.read_csv(csv_path)
    total = len(df)
    segment_col = "risk_segment" if "risk_segment" in df.columns else None

    if segment_col:
        counts = df[segment_col].value_counts()
        high = int(counts.get("high", 0))
        critical = int(counts.get("critical", 0))
        at_risk = high + critical
    else:
        at_risk = 0

    score_date = str(df["score_date"].iloc[0]) if "score_date" in df.columns else "—"
    valid_until = str(df["valid_until"].iloc[0]) if "valid_until" in df.columns else "—"

    return [
        InsightMetric(
            label="Clientes com score",
            value=f"{total:,}".replace(",", "."),
            unit="clientes",
            emphasis="neutral",
        ),
        InsightMetric(
            label="Em risco alto/crítico",
            value=f"{at_risk:,}".replace(",", "."),
            unit="clientes",
            emphasis="danger" if at_risk > 0 else "positive",
        ),
        InsightMetric(
            label="Score gerado em",
            value=score_date,
            unit=None,
            emphasis="neutral",
        ),
        InsightMetric(
            label="Válido até",
            value=valid_until,
            unit=None,
            emphasis="neutral",
        ),
    ]
