from __future__ import annotations
import csv
import json
from pathlib import Path
from ..models import ScoreRecord


def _case_dir(case_id: str) -> Path:
    return Path(__file__).parents[3] / "cases" / case_id


def _read_json(path: Path) -> dict | None:
    if not path.exists():
        return None
    with open(path) as f:
        return json.load(f)


def read_gate1_report(case_id: str) -> dict | None:
    return _read_json(_case_dir(case_id) / "qa" / "gate1_report.json")


def read_gate3_report(case_id: str) -> dict | None:
    return _read_json(_case_dir(case_id) / "qa" / "gate3_report.json")


def read_gate4_report(case_id: str) -> dict | None:
    return _read_json(_case_dir(case_id) / "qa" / "gate4_report.json")


def read_metrics_json(case_id: str) -> dict | None:
    return _read_json(_case_dir(case_id) / "qa" / "metrics.json")


def read_scorecard_json(case_id: str) -> dict | None:
    return _read_json(_case_dir(case_id) / "outputs" / "scorecard.json")


def read_scorecard_full_json(case_id: str) -> dict | None:
    return _read_json(_case_dir(case_id) / "outputs" / "diag001" / "scorecard_full.json")


def read_viability_json(case_id: str) -> dict | None:
    return _read_json(_case_dir(case_id) / "outputs" / "diag001" / "viability.json")


_SEGMENTS_CANDIDATES = [
    "segments_score_file.csv",
    "rfm_segments.csv",
    "segment_scores.csv",
    "expan001_segments.csv",
]


def _read_csv_raw(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        with open(path, newline="") as f:
            return list(csv.DictReader(f))
    except Exception:
        return []


def read_lead_scores_raw(case_id: str) -> list[dict]:
    return _read_csv_raw(_case_dir(case_id) / "outputs" / "lead_scores.csv")


def read_churn_scores_raw(case_id: str) -> list[dict]:
    return _read_csv_raw(_case_dir(case_id) / "outputs" / "churn_scores.csv")


def read_segments_score_csv(case_id: str) -> list[dict]:
    outputs = _case_dir(case_id) / "outputs"
    for candidate in _SEGMENTS_CANDIDATES:
        path = outputs / candidate
        if path.exists():
            return _read_csv_raw(path)
    return []


def read_score_records(case_id: str) -> list[ScoreRecord]:
    path = _case_dir(case_id) / "outputs" / "churn_scores.csv"
    if not path.exists():
        return []
    try:
        import pandas as pd
        df = pd.read_csv(path)
        results: list[ScoreRecord] = []
        for _, row in df.iterrows():
            def _get(col: str, default=None):
                v = row.get(col, default)
                return None if (v is None or (isinstance(v, float) and str(v) == "nan")) else v

            tier_raw = str(_get("risk_segment", "medium") or "medium").lower()
            tier_map = {"critical": "critical", "high": "high", "medium": "medium", "low": "low"}
            tier = tier_map.get(tier_raw, "medium")

            results.append(ScoreRecord(
                customer_id=str(_get("customer_id", _get("id", ""))),
                score=float(_get("churn_score", 0) or 0),
                tier=tier,
                churn_type=str(_get("churn_type")) if _get("churn_type") else None,
                avg_ticket=float(_get("avg_ticket")) if _get("avg_ticket") is not None else None,
                days_at_risk=int(_get("days_at_risk", 0) or 0),
                top_signal=str(_get("top_signal", "")),
                recommended_action=str(_get("recommended_action", "")),
                account_name=str(_get("account_name")) if _get("account_name") else None,
                mrr=float(_get("mrr")) if _get("mrr") is not None else None,
                days_to_renewal=int(_get("days_to_renewal")) if _get("days_to_renewal") is not None else None,
                cs_owner=str(_get("cs_owner")) if _get("cs_owner") else None,
            ))
        return results
    except Exception:
        return []
