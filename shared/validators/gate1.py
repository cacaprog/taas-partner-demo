"""QA Gate 1 — Input Validation."""

import json
from datetime import datetime
from pathlib import Path

import pandas as pd

from shared.schemas.ecomm_orders import ORDERS_SCHEMA, ORDERS_THRESHOLDS
from shared.schemas.saas_accounts import ACCOUNTS_SCHEMA, ACCOUNTS_THRESHOLDS

_REQUIRED_COLUMNS = {
    "ecommerce-pet":  ["order_id", "customer_email", "order_date", "order_status", "gmv", "product_category"],
    "ecommerce-moda": ["order_id", "customer_email", "order_date", "order_status", "gmv", "product_category"],
    "b2b-saas":       ["account_id", "account_name", "mrr", "plan", "contract_start", "status"],
}

_VERTICAL_DATE_COL = {
    "ecommerce-pet":  ("orders.csv", "order_date"),
    "ecommerce-moda": ("orders.csv", "order_date"),
    "b2b-saas":       ("accounts.csv", "contract_start"),
}


def check_schema_compliance(df: pd.DataFrame, case_id: str) -> dict:
    vertical = _case_to_vertical(case_id)
    required = _REQUIRED_COLUMNS.get(vertical, [])
    missing = [c for c in required if c not in df.columns]
    return {
        "name": "schema_compliance",
        "passed": len(missing) == 0,
        "errors": [f"Missing column: {c}" for c in missing],
    }


def check_customer_id_fill_rate(df: pd.DataFrame) -> dict:
    threshold = ORDERS_THRESHOLDS["customer_id_fill_rate"]
    if "customer_id" not in df.columns:
        return {"name": "customer_id_fill_rate", "passed": True, "note": "column absent"}
    rate = float(df["customer_id"].notna().mean())
    return {
        "name": "customer_id_fill_rate",
        "value": round(rate, 3),
        "threshold": threshold,
        "passed": rate >= threshold,
    }


def check_history_months(df: pd.DataFrame, date_col: str,
                          min_months: int = 18, hard_block_months: int = 12) -> dict:
    if date_col not in df.columns:
        return {"name": "history_months", "passed": False, "error": f"column {date_col!r} not found"}
    dates = pd.to_datetime(df[date_col], errors="coerce")
    months = (dates.max() - dates.min()).days / 30.0
    blocking = months < hard_block_months
    return {
        "name": "history_months",
        "value": round(months, 1),
        "threshold_recommended": min_months,
        "threshold_hard_block": hard_block_months,
        "passed": not blocking,
        "blocking": blocking,
    }


def check_duplicate_order_ids(df: pd.DataFrame) -> dict:
    if "order_id" not in df.columns:
        return {"name": "duplicate_order_ids", "passed": True, "note": "no order_id column"}
    n_dups = int(df["order_id"].duplicated().sum())
    return {
        "name": "duplicate_order_ids",
        "n_duplicates": n_dups,
        "passed": n_dups == 0,
    }


def check_negative_gmv(df: pd.DataFrame) -> dict:
    if "gmv" not in df.columns:
        return {"name": "negative_gmv", "passed": True, "note": "no gmv column"}
    n_neg = int((df["gmv"] < 0).sum())
    return {
        "name": "negative_gmv",
        "n_negative": n_neg,
        "passed": n_neg == 0,
    }


def run_gate1(case_id: str, data_dir: str) -> dict:
    data_path = Path(data_dir)
    vertical = _case_to_vertical(case_id)
    filename, date_col = _VERTICAL_DATE_COL[vertical]
    csv_path = data_path / filename

    if not csv_path.exists():
        report = {
            "case_id": case_id, "gate": 1, "timestamp": datetime.now().isoformat(),
            "status": "BLOCKED",
            "checks": [{"name": "file_existence", "passed": False, "error": f"{filename} not found"}],
            "warnings": [], "blocking_issues": [f"{filename} not found"],
            "reviewer": "Cairo Cananéa", "decision": "BLOCKED_PENDING_REVIEW",
        }
        _write_report(case_id, report)
        return report

    df = pd.read_csv(csv_path, parse_dates=[date_col] if date_col in pd.read_csv(csv_path, nrows=0).columns else [])

    checks = [
        check_schema_compliance(df, case_id),
        check_customer_id_fill_rate(df),
        check_history_months(df, date_col),
        check_duplicate_order_ids(df),
        check_negative_gmv(df),
    ]

    blocking = [c for c in checks if not c.get("passed", True) and c.get("blocking", False)]
    failed_non_blocking = [c for c in checks if not c.get("passed", True) and not c.get("blocking", False)]
    warnings = [c["name"] for c in failed_non_blocking]

    if blocking:
        status = "BLOCKED"
        decision = "BLOCKED_PENDING_REVIEW"
    elif warnings:
        status = "PASSED_WITH_WARNINGS"
        decision = "APPROVED_WITH_CAVEATS"
    else:
        status = "PASSED"
        decision = "APPROVED_FOR_DELIVERY"

    report = {
        "case_id": case_id, "gate": 1,
        "timestamp": datetime.now().isoformat(),
        "status": status, "checks": checks,
        "warnings": [f"{c['name']}: {c.get('value', '')} below threshold {c.get('threshold', '')}"
                     for c in failed_non_blocking],
        "blocking_issues": [c["name"] for c in blocking],
        "reviewer": "Cairo Cananéa", "decision": decision,
    }
    _write_report(case_id, report)
    return report


def _case_to_vertical(case_id: str) -> str:
    if "pet" in case_id:
        return "ecommerce-pet"
    if "moda" in case_id:
        return "ecommerce-moda"
    if "saas" in case_id:
        return "b2b-saas"
    raise ValueError(f"Cannot determine vertical from case_id: {case_id!r}")


def _write_report(case_id: str, report: dict) -> None:
    qa_dir = Path(f"cases/{case_id}/qa")
    qa_dir.mkdir(parents=True, exist_ok=True)
    with open(qa_dir / "gate1_report.json", "w") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
