from __future__ import annotations
from pathlib import Path
import pandas as pd
from ...models import InsightMetric


def build(case_id: str) -> list[InsightMetric]:
    csv_path = Path(__file__).parents[4] / "cases" / case_id / "outputs" / "channel_ranking.csv"
    if not csv_path.exists():
        return []

    df = pd.read_csv(csv_path)
    if df.empty:
        return []

    ltv_col = next((c for c in df.columns if "ltv" in c.lower() and "365" in c), None) or \
              next((c for c in df.columns if "ltv" in c.lower()), None)
    channel_col = next((c for c in df.columns if "channel" in c.lower() or "canal" in c.lower()), None)

    if not ltv_col or not channel_col:
        return []

    top_row = df.sort_values(ltv_col, ascending=False).iloc[0]
    top_channel = str(top_row[channel_col])
    top_ltv = top_row[ltv_col]

    ltv_365_formatted = f"R$ {top_ltv:,.0f}".replace(",", ".")

    bottom_row = df.sort_values(ltv_col, ascending=True).iloc[0]
    bottom_channel = str(bottom_row[channel_col])

    return [
        InsightMetric(
            label="Melhor canal (LTV D365)",
            value=top_channel,
            unit=None,
            emphasis="positive",
        ),
        InsightMetric(
            label=f"LTV D365 — {top_channel}",
            value=ltv_365_formatted,
            unit="por cliente adquirido",
            emphasis="positive",
        ),
        InsightMetric(
            label="Canal com menor LTV",
            value=bottom_channel,
            unit="candidato a reduzir budget",
            emphasis="warning",
        ),
    ]
