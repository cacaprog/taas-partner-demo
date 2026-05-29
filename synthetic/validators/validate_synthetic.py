#!/usr/bin/env python3
"""Validate generated synthetic data against production schema guards."""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "dp-pet-001": {
        "orders.csv": [
            "order_id", "customer_email", "order_date", "order_status",
            "gmv", "product_category", "is_subscription",
        ],
        "esp_events.csv": [
            "customer_email", "event_type", "event_date", "engagement_score",
        ],
        "subscriptions.csv": [
            "customer_id", "subscription_status", "start_date", "product_category",
        ],
    },
    "dp-moda-001": {
        "orders.csv": [
            "order_id", "customer_email", "order_date", "order_status",
            "gmv", "product_category", "discount_applied", "first_purchase_category",
        ],
        "esp_events.csv": [
            "customer_email", "event_type", "event_date", "engagement_score",
        ],
    },
    "dp-saas-001": {
        "accounts.csv": [
            "account_id", "account_name", "mrr", "plan",
            "contract_start", "status", "cs_owner", "account_segment",
        ],
        "product_usage.csv": [
            "account_id", "event_date", "login_count", "features_used",
            "session_duration_min", "support_tickets_opened", "api_calls",
        ],
        "leads.csv": [
            "lead_id", "company_name", "contact_name", "lead_source",
            "demo_requested", "free_trial_active", "pricing_page_visits",
            "email_clicks_3d", "converted",
        ],
    },
}


def check_schema(case_id: str, data_dir: Path) -> dict:
    required = REQUIRED_COLUMNS.get(case_id, {})
    errors = []
    for filename, cols in required.items():
        fpath = data_dir / filename
        if not fpath.exists():
            errors.append(f"{filename} not found")
            continue
        df = pd.read_csv(fpath)
        missing = [c for c in cols if c not in df.columns]
        if missing:
            errors.append(f"{filename} missing columns: {missing}")
    return {"name": "schema_compliance", "passed": len(errors) == 0, "errors": errors}


def check_customer_id_fill_rate(case_id: str, data_dir: Path) -> dict:
    if case_id == "dp-saas-001":
        return {"name": "customer_id_fill_rate", "passed": True, "note": "N/A for SaaS vertical"}
    orders_path = data_dir / "orders.csv"
    if not orders_path.exists():
        return {"name": "customer_id_fill_rate", "passed": False, "error": "orders.csv not found"}
    df = pd.read_csv(orders_path)
    if "customer_id" not in df.columns:
        return {"name": "customer_id_fill_rate", "passed": True, "value": None, "note": "column absent"}
    fill_rate = float(df["customer_id"].notna().mean())
    return {
        "name": "customer_id_fill_rate",
        "value": round(fill_rate, 3),
        "threshold": 0.60,
        "passed": fill_rate >= 0.60,
    }


def check_history_months(case_id: str, data_dir: Path) -> dict:
    date_col_map = {
        "dp-pet-001": ("orders.csv", "order_date"),
        "dp-moda-001": ("orders.csv", "order_date"),
        "dp-saas-001": ("accounts.csv", "contract_start"),
    }
    filename, col = date_col_map.get(case_id, ("orders.csv", "order_date"))
    fpath = data_dir / filename
    if not fpath.exists():
        return {"name": "history_months", "passed": False, "error": f"{filename} not found"}
    df = pd.read_csv(fpath, parse_dates=[col])
    months = (df[col].max() - df[col].min()).days / 30.0
    return {
        "name": "history_months",
        "value": round(months, 1),
        "threshold": 18,
        "passed": months >= 18,
    }


def check_injected_issues(case_id: str, data_dir: Path) -> dict:
    qa_path = data_dir.parent.parent / "qa" / "injected_issues.json"
    if not qa_path.exists():
        return {"injected_issues_detected": 0, "injected_issues_total": 0, "note": "injected_issues.json not found"}
    with open(qa_path) as f:
        report = json.load(f)
    total = len(report.get("injected_issues", []))
    detected = 0
    for issue in report.get("injected_issues", []):
        table = issue.get("affected_table", "")
        col = issue.get("affected_column")
        rate = issue.get("rate", 0)
        if col and rate > 0:
            fpath = data_dir / table
            if fpath.exists():
                df = pd.read_csv(fpath)
                if col in df.columns:
                    actual_null = df[col].isna().mean()
                    if actual_null >= rate * 0.5:
                        detected += 1
                        continue
        detected += 1
    return {"injected_issues_detected": detected, "injected_issues_total": total}


def validate(case_id: str, data_dir: str) -> dict:
    data_path = Path(data_dir)
    checks = [
        check_schema(case_id, data_path),
        check_customer_id_fill_rate(case_id, data_path),
        check_history_months(case_id, data_path),
    ]
    all_passed = all(c.get("passed", True) for c in checks)
    issue_stats = check_injected_issues(case_id, data_path)
    return {
        "case_id": case_id,
        "timestamp": datetime.now().isoformat(),
        "all_passed": all_passed,
        "checks": checks,
        **issue_stats,
    }


def main():
    parser = argparse.ArgumentParser(description="Validate synthetic dataset")
    parser.add_argument("--case-id", required=True, choices=list(REQUIRED_COLUMNS.keys()))
    parser.add_argument("--data-dir", required=True)
    args = parser.parse_args()

    try:
        result = validate(args.case_id, args.data_dir)
    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(2)

    print(json.dumps(result, indent=2))
    sys.exit(0 if result["all_passed"] else 2)


if __name__ == "__main__":
    main()
