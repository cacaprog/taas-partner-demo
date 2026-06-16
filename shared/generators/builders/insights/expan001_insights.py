from __future__ import annotations
from pathlib import Path
import pandas as pd
from ...models import InsightMetric


def build(case_id: str) -> list[InsightMetric]:
    csv_path = Path(__file__).parents[4] / "cases" / case_id / "outputs" / "segments_score_file.csv"
    if not csv_path.exists():
        return []

    df = pd.read_csv(csv_path)
    if df.empty:
        return []

    segment_col = next((c for c in df.columns if "segment" in c.lower() or "rfm" in c.lower()), None)
    ltv_col = next((c for c in df.columns if "ltv_12" in c.lower()), None)
    total = len(df)

    if segment_col:
        segment_counts = df[segment_col].value_counts()
        top_segment = segment_counts.index[0]
        top_count = int(segment_counts.iloc[0])
        top_pct = f"{top_count / total * 100:.0f}%"
    else:
        top_segment = "—"
        top_pct = "—"

    if ltv_col:
        hv_mask = df[segment_col].str.lower().str.contains("champion|alto|vip|high", na=False) if segment_col else pd.Series([False] * len(df))
        hv_ltv = df.loc[hv_mask, ltv_col].mean() if hv_mask.any() else df[ltv_col].max()
        hv_ltv_fmt = f"R$ {hv_ltv:,.0f}".replace(",", ".")
    else:
        hv_ltv_fmt = "—"

    return [
        InsightMetric(
            label="Clientes segmentados",
            value=f"{total:,}".replace(",", "."),
            unit="clientes",
            emphasis="neutral",
        ),
        InsightMetric(
            label="LTV 12m — alto valor",
            value=hv_ltv_fmt,
            unit="média do segmento",
            emphasis="positive",
        ),
        InsightMetric(
            label="Maior segmento",
            value=top_segment,
            unit=top_pct + " da base ativa",
            emphasis="neutral",
        ),
    ]
