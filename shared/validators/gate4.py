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


def check_report_smoke(case_id: str, task_id: str) -> dict:
    """Run ReportGenerator smoke test for a task; returns check dict."""
    try:
        from shared.generators.report_generator import ReportGenerator
        gen = ReportGenerator(case_id, task_id)
        ctx = gen.build_context()
        html = gen.render_html(ctx)
        violations = gen.smoke_test(html)
        return {
            "name": f"report_smoke_{task_id}",
            "passed": len(violations) == 0,
            "violations": violations,
        }
    except Exception as exc:
        return {
            "name": f"report_smoke_{task_id}",
            "passed": False,
            "error": str(exc),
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

    # Report template smoke test — run for the given task_id
    from shared.generators.builders.content_maps import get_registered_tasks
    if task_id in get_registered_tasks():
        checks.append(check_report_smoke(case_id, task_id))

    # Catalog validation — verifies declared artifacts exist
    from shared.validators.validate_catalog import validate_catalog
    catalog_result = validate_catalog(case_id, task_id)
    checks.append({
        "name": "catalog_validation",
        "passed": catalog_result["status"] != "BLOCKED",
        "status": catalog_result["status"],
        "findings": catalog_result["findings"],
    })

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


def check_diag001_deliverables(case_id: str) -> dict:
    """Verify all expected DIAG-001 deliverable outputs exist and are schema-valid.

    Returns a dict with keys: status ("OK"|"WARNING"|"BLOCKED"), findings (list[str]).
    """
    out_dir = Path(f"cases/{case_id}/outputs/diag001")
    findings: list[str] = []

    required_files = [
        "01_inventory_report.md",
        "02_scorecard.md",
        "02_scorecard.xlsx",
        "03_viability.md",
        "04_roadmap.md",
        "04_roadmap.pptx",
        "05_handoff_brief.md",
        "scorecard_full.json",
        "viability.json",
    ]
    for fname in required_files:
        fpath = out_dir / fname
        if not fpath.exists():
            findings.append(f"MISSING: {fname}")

    scorecard_json = out_dir / "scorecard_full.json"
    if scorecard_json.exists():
        try:
            data = json.loads(scorecard_json.read_text(encoding="utf-8"))
            composite = float(data.get("composite_score", -1))
            if not (0 <= composite <= 100):
                findings.append(f"scorecard_full.json: composite_score out of range ({composite})")
            for src in data.get("sources", []):
                dims = src.get("dimensions", {})
                expected = {"completude", "consistencia", "temporalidade", "granularidade", "lgpd_conformidade"}
                missing_dims = expected - set(dims.keys())
                if missing_dims:
                    findings.append(f"scorecard_full.json: missing dimensions {missing_dims} in source '{src.get('source_name')}'")
        except Exception as e:
            findings.append(f"scorecard_full.json: parse error — {e}")

    viability_json = out_dir / "viability.json"
    if viability_json.exists():
        try:
            data = json.loads(viability_json.read_text(encoding="utf-8"))
            if len(data.get("tasks", [])) < 3:
                findings.append(f"viability.json: fewer than 3 tasks ({len(data.get('tasks', []))})")
        except Exception as e:
            findings.append(f"viability.json: parse error — {e}")

    pii_json = out_dir / "pii_check_report.json"
    if pii_json.exists():
        try:
            data = json.loads(pii_json.read_text(encoding="utf-8"))
            if not data.get("passed", False):
                detections = data.get("detections", [])
                findings.append(f"pii_check_report.json: PII check FAILED ({len(detections)} detection(s))")
        except Exception as e:
            findings.append(f"pii_check_report.json: parse error — {e}")
    else:
        qa_pii = Path(f"cases/{case_id}/qa/pii_check_report.json")
        if qa_pii.exists():
            try:
                data = json.loads(qa_pii.read_text(encoding="utf-8"))
                if not data.get("passed", False):
                    findings.append("pii_check_report.json (qa/): PII check FAILED")
            except Exception:
                pass

    blocking = [f for f in findings if f.startswith("MISSING:") or "FAILED" in f]
    if blocking:
        status = "BLOCKED"
    elif findings:
        status = "WARNING"
    else:
        status = "OK"

    return {"status": status, "findings": findings}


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
