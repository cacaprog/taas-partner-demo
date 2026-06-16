"""QA Gate 3 — Model Performance."""

import json
from datetime import datetime
from pathlib import Path


def check_auc_roc(value: float, threshold: float = 0.70) -> dict:
    return {
        "name": "auc_roc",
        "value": round(value, 4),
        "threshold": threshold,
        "passed": value >= threshold,
        "blocking": value < threshold,
    }


def check_precision_top20(value: float, threshold: float = 0.55) -> dict:
    return {
        "name": "precision_top20",
        "value": round(value, 4),
        "threshold": threshold,
        "passed": value >= threshold,
        "blocking": False,
    }


def check_ks_statistic(value: float, threshold: float = 0.25) -> dict:
    return {
        "name": "ks_statistic",
        "value": round(value, 4),
        "threshold": threshold,
        "passed": value >= threshold,
        "blocking": False,
    }


def check_brier_score(value: float, threshold: float = 0.20) -> dict:
    return {
        "name": "brier_score",
        "value": round(value, 4),
        "threshold": threshold,
        "passed": value <= threshold,
        "blocking": False,
    }


def check_lift_decile1(value: float, threshold: float = 2.0) -> dict:
    return {
        "name": "lift_decile1",
        "value": round(value, 4),
        "threshold": threshold,
        "passed": value >= threshold,
        "blocking": False,
    }


def run_gate3(case_id: str, task_id: str, metrics_json_path: str,
              qa_dir: str | None = None, auc_threshold: float = 0.70) -> dict:
    path = Path(metrics_json_path)
    if not path.exists():
        report = {
            "case_id": case_id, "task_id": task_id, "gate": 3,
            "timestamp": datetime.now().isoformat(),
            "status": "BLOCKED",
            "checks": [{"name": "file_existence", "passed": False}],
            "warnings": [], "blocking_issues": [f"metrics.json not found"],
            "reviewer": "Cairo Cananéa", "decision": "BLOCKED_PENDING_REVIEW",
        }
        _write_report(case_id, report, qa_dir)
        return report

    with open(path) as f:
        metrics = json.load(f)

    checks = []
    if "auc_roc" in metrics:
        checks.append(check_auc_roc(metrics["auc_roc"], threshold=auc_threshold))
    if "precision_top20" in metrics:
        checks.append(check_precision_top20(metrics["precision_top20"]))
    if "ks_statistic" in metrics:
        checks.append(check_ks_statistic(metrics["ks_statistic"]))
    if "brier_score" in metrics:
        checks.append(check_brier_score(metrics["brier_score"]))
    if "lift_decile1" in metrics:
        checks.append(check_lift_decile1(metrics["lift_decile1"]))

    blocking = [c for c in checks if c.get("blocking", False)]
    warnings = [c["name"] for c in checks if not c.get("passed", True) and not c.get("blocking", False)]

    status = "BLOCKED" if blocking else ("PASSED_WITH_WARNINGS" if warnings else "PASSED")
    decision = "BLOCKED_PENDING_REVIEW" if blocking else "APPROVED_FOR_DELIVERY"

    report = {
        "case_id": case_id, "task_id": task_id, "gate": 3,
        "timestamp": datetime.now().isoformat(),
        "status": status, "checks": checks,
        "warnings": warnings,
        "blocking_issues": [c["name"] for c in blocking],
        "reviewer": "Cairo Cananéa", "decision": decision,
    }
    _write_report(case_id, report, qa_dir)
    return report


def _write_report(case_id: str, report: dict, qa_dir: str | None = None) -> None:
    path = Path(qa_dir) if qa_dir else Path(f"cases/{case_id}/qa")
    path.mkdir(parents=True, exist_ok=True)
    with open(path / "gate3_report.json", "w") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
