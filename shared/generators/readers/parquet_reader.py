from __future__ import annotations
from pathlib import Path
from ..models import TrendPoint, CohortChannel
from ..errors import InputValidationError

_CASES_ROOT = Path(__file__).parents[3] / "cases"


def read_churn_history(case_id: str) -> list[TrendPoint]:
    path = _CASES_ROOT / case_id / "outputs" / "churn_history.parquet"
    if not path.exists():
        return []
    try:
        import pandas as pd
        df = pd.read_parquet(path)
        results: list[TrendPoint] = []
        for _, row in df.iterrows():
            results.append(TrendPoint(
                period_label=str(row.get("week_label", row.get("period_label", ""))),
                period_start=str(row.get("period_start", "")),
                value=float(row.get("pct_at_risk", row.get("value", 0))),
                secondary_value=float(row["mrr_at_risk"]) if "mrr_at_risk" in row and row["mrr_at_risk"] is not None else None,
            ))
        return results
    except Exception:
        return []


def read_cohort_by_channel(case_id: str) -> list[CohortChannel]:
    path = _CASES_ROOT / case_id / "outputs" / "cohort_by_channel.parquet"
    if not path.exists():
        return []
    try:
        import pandas as pd
        df = pd.read_parquet(path)
        results: list[CohortChannel] = []
        for _, row in df.iterrows():
            curve_cols = [c for c in df.columns if c.startswith("m") and c[1:].isdigit()]
            curve_cols.sort(key=lambda c: int(c[1:]))
            retention_curve = [float(row[c]) for c in curve_cols if c in row]
            results.append(CohortChannel(
                channel=str(row.get("channel", "")),
                ltv_d30=float(row.get("ltv_d30", 0)),
                ltv_d90=float(row.get("ltv_d90", 0)),
                ltv_d180=float(row.get("ltv_d180", 0)),
                ltv_d365=float(row.get("ltv_d365", 0)),
                cac=float(row["cac"]) if "cac" in row and row["cac"] is not None else None,
                payback_days=int(row["payback_days"]) if "payback_days" in row and row["payback_days"] is not None else None,
                quality_stars=int(row.get("quality_stars", 2)),
                retention_curve=retention_curve,
                budget_current=float(row["budget_current"]) if "budget_current" in row and row["budget_current"] is not None else None,
                budget_suggested=float(row["budget_suggested"]) if "budget_suggested" in row and row["budget_suggested"] is not None else None,
                budget_delta_pct=float(row["budget_delta_pct"]) if "budget_delta_pct" in row and row["budget_delta_pct"] is not None else None,
                expected_ltv_impact=float(row["expected_ltv_impact"]) if "expected_ltv_impact" in row and row["expected_ltv_impact"] is not None else None,
            ))
        return results
    except Exception:
        return []
