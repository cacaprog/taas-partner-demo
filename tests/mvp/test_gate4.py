"""Gate 4 — Output Completeness tests."""

import json
import pandas as pd
import pytest


def test_score_file_schema_passes_valid_churn_file(tmp_path):
    from shared.validators.gate4 import check_score_file_schema
    df = pd.DataFrame({
        "customer_id": ["c1", "c2"],
        "customer_email": ["a@b.com", "c@d.com"],
        "churn_score": [0.7, 0.3],
        "risk_segment": ["high", "low"],
        "recommended_action": ["Win-back campaign", "Monitor"],
        "model_version": ["reten-001-v1", "reten-001-v1"],
        "score_date": ["2026-05-28", "2026-05-28"],
        "valid_until": ["2026-06-27", "2026-06-27"],
    })
    csv_path = tmp_path / "churn_scores.csv"
    df.to_csv(csv_path, index=False)
    result = check_score_file_schema(str(csv_path), "ecommerce-pet")
    assert result["passed"] is True


def test_score_file_schema_fails_missing_column(tmp_path):
    from shared.validators.gate4 import check_score_file_schema
    df = pd.DataFrame({"customer_id": ["c1"], "churn_score": [0.7]})
    csv_path = tmp_path / "churn_scores.csv"
    df.to_csv(csv_path, index=False)
    result = check_score_file_schema(str(csv_path), "ecommerce-pet")
    assert result["passed"] is False


def test_customer_coverage_passes_above_95_percent(tmp_path):
    from shared.validators.gate4 import check_customer_coverage
    active = pd.DataFrame({"customer_id": [f"c{i}" for i in range(100)]})
    scored = pd.DataFrame({"customer_id": [f"c{i}" for i in range(97)]})
    result = check_customer_coverage(scored, active, "customer_id")
    assert result["passed"] is True


def test_customer_coverage_blocks_below_95_percent(tmp_path):
    from shared.validators.gate4 import check_customer_coverage
    active = pd.DataFrame({"customer_id": [f"c{i}" for i in range(100)]})
    scored = pd.DataFrame({"customer_id": [f"c{i}" for i in range(90)]})
    result = check_customer_coverage(scored, active, "customer_id")
    assert result["passed"] is False


def test_report_sections_passes_with_all_sections(tmp_path):
    from shared.validators.gate4 import check_report_sections
    report = tmp_path / "report.md"
    report.write_text("# Report\n## 1.\n## 2.\n## 3.\n## 4.\n## 5.\n")
    result = check_report_sections(str(report), ["## 1.", "## 2.", "## 3."])
    assert result["passed"] is True


def test_report_sections_fails_missing_section(tmp_path):
    from shared.validators.gate4 import check_report_sections
    report = tmp_path / "report.md"
    report.write_text("# Report\n## 1.\nContent\n")
    result = check_report_sections(str(report), ["## 1.", "## 5. Missing"])
    assert result["passed"] is False
