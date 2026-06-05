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
    """Merge cohort_by_channel.parquet + ltv_channel.parquet + channel_ranking.csv.

    The pipeline stores retention rates and LTV in separate files with different
    column names than the CohortChannel model expects. This reader reconciles them:
    - retention_dXX  -> retention_curve + LTV proxy via avg_ltv * retention_dXX
    - quality_score  -> quality_stars (1-3 scale)
    """
    retention_path = _CASES_ROOT / case_id / "data" / "processed" / "cohort_by_channel.parquet"
    if not retention_path.exists():
        return []
    try:
        import pandas as pd

        df = pd.read_parquet(retention_path)

        # Merge LTV data if available
        ltv_path = _CASES_ROOT / case_id / "data" / "processed" / "ltv_channel.parquet"
        if ltv_path.exists():
            ltv_df = pd.read_parquet(ltv_path)[["channel", "avg_ltv"]]
            df = df.merge(ltv_df, on="channel", how="left")
        if "avg_ltv" not in df.columns:
            df["avg_ltv"] = 0.0

        # Merge quality score from channel_ranking.csv if available
        ranking_path = _CASES_ROOT / case_id / "outputs" / "channel_ranking.csv"
        if ranking_path.exists():
            try:
                rank_df = pd.read_csv(ranking_path)[["channel", "quality_score"]]
                df = df.merge(rank_df, on="channel", how="left")
            except Exception:
                pass
        if "quality_score" not in df.columns:
            df["quality_score"] = 0.6

        results: list[CohortChannel] = []
        for _, row in df.iterrows():
            avg_ltv = float(row.get("avg_ltv", 0) or 0)
            r30  = float(row.get("retention_d30",  0) or 0)
            r90  = float(row.get("retention_d90",  0) or 0)
            r180 = float(row.get("retention_d180", 0) or 0)
            r365 = float(row.get("retention_d365", 0) or 0)

            # LTV proxy: avg_ltv scaled by cumulative retention at each horizon
            ltv_d30  = round(avg_ltv * r30,  2)
            ltv_d90  = round(avg_ltv * r90,  2)
            ltv_d180 = round(avg_ltv * r180, 2)
            ltv_d365 = round(avg_ltv * r365, 2) if r365 > 0 else round(avg_ltv, 2)

            # Sparse retention curve mapped to M1, M3, M6, M12
            curve: list = [None] * 12
            curve[0]  = r30
            curve[2]  = r90
            curve[5]  = r180
            curve[11] = r365

            qs = float(row.get("quality_score", 0.6) or 0.6)
            quality_stars = 3 if qs >= 0.8 else (2 if qs >= 0.55 else 1)

            results.append(CohortChannel(
                channel=str(row.get("channel", "")),
                ltv_d30=ltv_d30,
                ltv_d90=ltv_d90,
                ltv_d180=ltv_d180,
                ltv_d365=ltv_d365,
                cac=float(row["cac"]) if "cac" in row and row["cac"] is not None else None,
                payback_days=int(row["payback_days"]) if "payback_days" in row and row["payback_days"] is not None else None,
                quality_stars=quality_stars,
                retention_curve=curve,
                budget_current=float(row["budget_current"]) if "budget_current" in row and row["budget_current"] is not None else None,
                budget_suggested=float(row["budget_suggested"]) if "budget_suggested" in row and row["budget_suggested"] is not None else None,
                budget_delta_pct=float(row["budget_delta_pct"]) if "budget_delta_pct" in row and row["budget_delta_pct"] is not None else None,
                expected_ltv_impact=float(row["expected_ltv_impact"]) if "expected_ltv_impact" in row and row["expected_ltv_impact"] is not None else None,
            ))
        return results
    except Exception:
        return []


def read_channel_ranking_csv(case_id: str) -> "pd.DataFrame | None":
    path = _CASES_ROOT / case_id / "outputs" / "channel_ranking.csv"
    if not path.exists():
        return None
    try:
        import pandas as pd
        return pd.read_csv(path)
    except Exception:
        return None
