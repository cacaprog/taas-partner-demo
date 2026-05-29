from __future__ import annotations
from pathlib import Path
import pandas as pd
from ...models import InsightMetric


def build(case_id: str) -> list[InsightMetric]:
    csv_path = Path(__file__).parents[4] / "cases" / case_id / "outputs" / "lead_scores.csv"
    if not csv_path.exists():
        return []

    df = pd.read_csv(csv_path)
    if df.empty:
        return []

    tier_col = next((c for c in df.columns if "tier" in c.lower() or "priority" in c.lower()), None)
    if not tier_col:
        return []

    counts = df[tier_col].value_counts()
    hot = int(counts.get("hot", 0))
    warm = int(counts.get("warm", 0))
    nurture = int(counts.get("nurture", 0))
    suppress = int(counts.get("suppress", 0))

    return [
        InsightMetric(
            label="Leads hot (ação imediata)",
            value=str(hot),
            unit="leads",
            emphasis="positive" if hot > 0 else "neutral",
        ),
        InsightMetric(
            label="Leads warm",
            value=str(warm),
            unit="leads",
            emphasis="neutral",
        ),
        InsightMetric(
            label="Leads em nutrição",
            value=str(nurture),
            unit="leads",
            emphasis="neutral",
        ),
        InsightMetric(
            label="Leads suprimidos",
            value=str(suppress),
            unit="leads",
            emphasis="warning" if suppress > 0 else "neutral",
        ),
    ]
