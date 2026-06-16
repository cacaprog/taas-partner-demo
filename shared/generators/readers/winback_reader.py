from __future__ import annotations
import base64
import io
from pathlib import Path
from ..models import WinBackSegment

_CASES_ROOT = Path(__file__).parents[3] / "cases"


def read_winback_segments(case_id: str) -> list[WinBackSegment]:
    path = _CASES_ROOT / case_id / "outputs" / "winback_segments.csv"
    if not path.exists():
        return []
    try:
        import pandas as pd
        df = pd.read_csv(path)
        results: list[WinBackSegment] = []
        for _, row in df.iterrows():
            buf = io.StringIO()
            pd.DataFrame([row]).to_csv(buf, index=False)
            payload = base64.b64encode(buf.getvalue().encode("utf-8")).decode("ascii")
            results.append(WinBackSegment(
                segment_name=str(row.get("segment_name", "")),
                criterion=str(row.get("criterion", "")),
                customer_count=int(row.get("customer_count", 0)),
                ltv_avg=float(row["ltv_avg"]) if "ltv_avg" in row and row["ltv_avg"] is not None and str(row["ltv_avg"]) != "nan" else None,
                estimated_recoverable_revenue=float(row["estimated_recoverable_revenue"]) if "estimated_recoverable_revenue" in row and row["estimated_recoverable_revenue"] is not None and str(row["estimated_recoverable_revenue"]) != "nan" else None,
                top_cancellation_reason=str(row["top_cancellation_reason"]) if "top_cancellation_reason" in row and row["top_cancellation_reason"] is not None and str(row["top_cancellation_reason"]) != "nan" else None,
                pct_with_active_email=float(row["pct_with_active_email"]) if "pct_with_active_email" in row and row["pct_with_active_email"] is not None and str(row["pct_with_active_email"]) != "nan" else None,
                action=str(row["action"]) if "action" in row and row["action"] is not None and str(row["action"]) != "nan" else None,
                download_payload=payload,
            ))
        return results
    except Exception:
        return []
