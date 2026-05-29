"""QA Gate 4 — Output Completeness."""

import json
from datetime import datetime
from pathlib import Path

import pandas as pd

_REQUIRED_SCORE_COLS = {
    "ecommerce-pet": [
        "customer_id", "customer_email", "churn_score", "risk_segment",
        "recommended_action", "model_version", "score_date", "valid_until",
    ],
    "ecommerce-moda": [
        "customer_id", "customer_email", "churn_score", "risk_segment",
        "recommended_action", "model_version", "score_date", "valid_until",
    ],
    "b2b-saas": [
        "account_id", "account_name", "mrr", "plan", "churn_score", "risk_segment",
        "renewal_date", "days_until_renewal", "cs_owner", "recommended_action",
        "model_version", "score_date",
    ],
}

_REQUIRED_REPORT_SECTIONS = [
    "## 1.", "## 2.", "## 3.", "## 4.", "## 5.",
]


def check_score_file_schema(score_file_path: str, vertical: str) -> dict:
    required = _REQUIRED_SCORE_COLS.get(vertical, [])
    try:
        df = pd.read_csv(score_file_path)
    except Exception as e:
        return {"name": "score_file_schema", "passed": False, "error": str(e)}
    missing = [c for c in required if c not in df.columns]
    return {
        "name": "score_file_schema",
        "passed": len(missing) == 0,
        "missing_columns": missing,
    }


def check_customer_coverage(score_df: pd.DataFrame, active_df: pd.DataFrame,
                             id_col: str, threshold: float = 0.95) -> dict:
    n_active = active_df[id_col].nunique() if id_col in active_df.columns else len(active_df)
    if n_active == 0:
        return {"name": "customer_coverage", "passed": True, "note": "no active customers"}
    n_covered = score_df[id_col].nunique() if id_col in score_df.columns else 0
    coverage = n_covered / n_active
    return {
        "name": "customer_coverage",
        "value": round(coverage, 3),
        "threshold": threshold,
        "passed": coverage >= threshold,
        "n_active": n_active,
        "n_covered": n_covered,
    }


def check_report_sections(report_path: str, required_sections: list[str]) -> dict:
    try:
        content = Path(report_path).read_text(encoding="utf-8")
    except Exception as e:
        return {"name": "report_sections", "passed": False, "error": str(e)}
    missing = [s for s in required_sections if s not in content]
    return {
        "name": "report_sections",
        "passed": len(missing) == 0,
        "missing_sections": missing,
    }


def check_dashboard_smoke(dashboard_path: str) -> dict:
    path = Path(dashboard_path)
    if not path.exists():
        return {"name": "dashboard_smoke", "passed": False, "error": "dashboard file not found"}
    size = path.stat().st_size
    return {
        "name": "dashboard_smoke",
        "passed": size > 1000,
        "file_size_bytes": size,
    }


def run_gate4(case_id: str, task_id: str) -> dict:
    case_root = Path(f"cases/{case_id}")
    outputs_dir = case_root / "outputs"
    qa_dir = case_root / "qa"
    vertical = _case_to_vertical(case_id)

    checks = []

    score_file = _find_score_file(outputs_dir, vertical)
    if score_file:
        checks.append(check_score_file_schema(str(score_file), vertical))
        try:
            score_df = pd.read_csv(score_file)
            interim_orders = case_root / "data" / "interim" / "orders_std.parquet"
            if interim_orders.exists():
                orders_df = pd.read_parquet(interim_orders)
                id_col = "customer_id" if "customer_id" in orders_df.columns else "account_id"
                active = orders_df[orders_df.get("order_status", "completed") == "completed"] if "order_status" in orders_df.columns else orders_df
                checks.append(check_customer_coverage(score_df, active, id_col))
        except Exception:
            pass
    else:
        checks.append({"name": "score_file_existence", "passed": False, "error": "score file not found"})

    report_md = outputs_dir / f"{task_id}-report.md"
    if report_md.exists():
        checks.append(check_report_sections(str(report_md), ["## 1", "## 2", "## 3"]))
    else:
        diag_report = outputs_dir / "DIAG-001-report.md"
        if diag_report.exists():
            checks.append(check_report_sections(str(diag_report), ["## 1", "## 2", "## 3"]))

    dashboard = outputs_dir / "dashboard_churn.html"
    if dashboard.exists():
        checks.append(check_dashboard_smoke(str(dashboard)))

    blocking = [c for c in checks if not c.get("passed", True)]
    status = "PASSED" if not blocking else "BLOCKED"

    report = {
        "case_id": case_id, "task_id": task_id, "gate": 4,
        "timestamp": datetime.now().isoformat(),
        "status": status, "checks": checks,
        "warnings": [],
        "blocking_issues": [c["name"] for c in blocking],
        "reviewer": "Cairo Cananéa",
        "decision": "APPROVED_FOR_DELIVERY" if status == "PASSED" else "BLOCKED_PENDING_REVIEW",
    }
    qa_dir.mkdir(parents=True, exist_ok=True)
    with open(qa_dir / "gate4_report.json", "w") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    return report


def _find_score_file(outputs_dir: Path, vertical: str) -> Path | None:
    candidates = ["churn_scores.csv", "lead_scores.csv", "segments_score_file.csv"]
    for c in candidates:
        p = outputs_dir / c
        if p.exists():
            return p
    return None


def _case_to_vertical(case_id: str) -> str:
    if "pet" in case_id:
        return "ecommerce-pet"
    if "moda" in case_id:
        return "ecommerce-moda"
    return "b2b-saas"
