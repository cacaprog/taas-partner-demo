"""QA Gate 2 — Feature Quality."""

import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd


def check_missing_rate(df: pd.DataFrame, threshold: float = 0.20) -> dict:
    feature_cols = [c for c in df.columns if c != "churn_label"]
    bad = {}
    for col in feature_cols:
        rate = float(df[col].isna().mean())
        if rate > threshold:
            bad[col] = round(rate, 3)
    return {
        "name": "missing_rate",
        "threshold": threshold,
        "passed": len(bad) == 0,
        "high_missing_features": bad,
    }


def check_leakage(df: pd.DataFrame, target_col: str, threshold: float = 0.95) -> dict:
    feature_cols = [c for c in df.columns if c != target_col]
    leaked = {}
    if target_col not in df.columns:
        return {"name": "leakage_check", "passed": True, "note": "no target column"}
    y = df[target_col]
    for col in feature_cols:
        try:
            corr = float(abs(df[col].astype(float).corr(y)))
            if corr > threshold:
                leaked[col] = round(corr, 3)
        except Exception:
            pass
    return {
        "name": "leakage_check",
        "threshold": threshold,
        "passed": len(leaked) == 0,
        "blocking": len(leaked) > 0,
        "leaked_features": leaked,
    }


def check_psi(df_train: pd.DataFrame, df_infer: pd.DataFrame,
              threshold: float = 0.20) -> dict:
    numeric_cols = df_train.select_dtypes(include=[np.number]).columns
    high_psi = {}
    for col in numeric_cols:
        if col in df_infer.columns:
            psi = _compute_psi(df_train[col].dropna(), df_infer[col].dropna())
            if psi > threshold:
                high_psi[col] = round(psi, 3)
    return {
        "name": "psi_check",
        "threshold": threshold,
        "passed": len(high_psi) == 0,
        "high_psi_features": high_psi,
    }


def check_churn_volume(df: pd.DataFrame, churn_col: str,
                        min_events: int = 100) -> dict:
    if churn_col not in df.columns:
        return {"name": "churn_volume", "passed": True, "note": "no churn column"}
    n_churned = int((df[churn_col] == 1).sum())
    return {
        "name": "churn_volume",
        "n_churn_events": n_churned,
        "threshold": min_events,
        "passed": n_churned >= min_events,
    }


def run_gate2(case_id: str, task_id: str, features_parquet: str) -> dict:
    from pathlib import Path
    path = Path(features_parquet)
    if not path.exists():
        report = _make_report(case_id, task_id, "BLOCKED",
                              [{"name": "file_existence", "passed": False}],
                              [f"{path.name} not found"])
        _write_report(case_id, report)
        return report

    df = pd.read_parquet(path)
    churn_col = "churn_label" if "churn_label" in df.columns else None
    checks = [
        check_missing_rate(df),
        check_leakage(df, churn_col) if churn_col else {"name": "leakage_check", "passed": True, "note": "no target col"},
        check_psi(df, df),
        check_churn_volume(df, churn_col) if churn_col else {"name": "churn_volume", "passed": True, "note": "no target col"},
    ]
    blocking = [c for c in checks if not c.get("passed", True) and c.get("blocking", False)]
    report = _make_report(case_id, task_id,
                          "BLOCKED" if blocking else "PASSED",
                          checks, [c["name"] for c in blocking])
    _write_report(case_id, report)
    return report


def _compute_psi(expected: pd.Series, actual: pd.Series, buckets: int = 10) -> float:
    eps = 1e-4
    bins = np.percentile(expected, np.linspace(0, 100, buckets + 1))
    bins = np.unique(bins)
    if len(bins) < 2:
        return 0.0
    exp_counts = np.histogram(expected, bins=bins)[0]
    act_counts = np.histogram(actual, bins=bins)[0]
    exp_pct = exp_counts / max(exp_counts.sum(), 1) + eps
    act_pct = act_counts / max(act_counts.sum(), 1) + eps
    return float(np.sum((act_pct - exp_pct) * np.log(act_pct / exp_pct)))


def _make_report(case_id, task_id, status, checks, blocking_issues):
    return {
        "case_id": case_id, "task_id": task_id, "gate": 2,
        "timestamp": datetime.now().isoformat(),
        "status": status, "checks": checks,
        "warnings": [c["name"] for c in checks if not c.get("passed", True) and not c.get("blocking", False)],
        "blocking_issues": blocking_issues,
        "reviewer": "Cairo Cananéa",
        "decision": "BLOCKED_PENDING_REVIEW" if status == "BLOCKED" else "APPROVED_FOR_DELIVERY",
    }


def _write_report(case_id: str, report: dict) -> None:
    qa_dir = Path(f"cases/{case_id}/qa")
    qa_dir.mkdir(parents=True, exist_ok=True)
    with open(qa_dir / "gate2_report.json", "w") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
