"""Integration tests for diag001_scorecard_pdf and diag001_scorecard_xlsx."""

import json
from pathlib import Path

import pytest


def _saas_engagement():
    from shared.generators.builders.diag001_models import EngagementConfig
    return EngagementConfig(
        case_id="dp-saas-001",
        vertical="b2b-saas",
        client_label="SaaS Parceiro",
        declared_objective="Reduzir churn de contratos",
        analyst="Cairo Cananéa",
        engagement_date="2026-06-02",
        dpa_confirmed=False,
    )


_QUALITY_REPORT = {
    "customer_id_fill_rate": 0.96,
    "channel_source_fill_rate": 0.80,
    "history_months": 16.0,
    "mrr_mismatch": False,
    "product_usage_available": 1.0,
    "total_rows": 3000,
    "gate1_status": "OK",
}

_GATE1 = {
    "checks": [
        {"name": "schema_compliance", "passed": True},
        {"name": "negative_gmv", "passed": True},
        {"name": "duplicate_order_ids", "passed": True},
    ]
}


def test_scorecard_xlsx_has_two_sheets(tmp_path, monkeypatch):
    import openpyxl
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cases" / "dp-saas-001" / "outputs" / "diag001").mkdir(parents=True)

    from shared.generators.builders.diag001_scorecard_pdf import build as build_pdf
    from shared.generators.builders.diag001_scorecard_xlsx import build as build_xlsx
    from shared.generators.builders.diag001_models import PiiCheckReport
    from shared.generators.builders.diag001_vertical_config import get_config

    config = get_config("b2b-saas")
    engagement = _saas_engagement()
    pii = PiiCheckReport(passed=True, detections=[], dpa_confirmed=False)

    result = build_pdf("dp-saas-001", config, engagement, _QUALITY_REPORT, _GATE1, pii)

    xlsx_path = tmp_path / "cases" / "dp-saas-001" / "outputs" / "diag001" / "02_scorecard.xlsx"
    build_xlsx(result, xlsx_path)

    assert xlsx_path.exists()
    wb = openpyxl.load_workbook(xlsx_path)
    assert "Scorecard" in wb.sheetnames
    assert "Resumo" in wb.sheetnames


def test_scorecard_sheet_has_five_dimension_rows_per_source(tmp_path, monkeypatch):
    import openpyxl
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cases" / "dp-saas-001" / "outputs" / "diag001").mkdir(parents=True)

    from shared.generators.builders.diag001_scorecard_pdf import build as build_pdf
    from shared.generators.builders.diag001_scorecard_xlsx import build as build_xlsx
    from shared.generators.builders.diag001_models import PiiCheckReport
    from shared.generators.builders.diag001_vertical_config import get_config

    config = get_config("b2b-saas")
    engagement = _saas_engagement()
    pii = PiiCheckReport(passed=True, detections=[], dpa_confirmed=False)

    result = build_pdf("dp-saas-001", config, engagement, _QUALITY_REPORT, _GATE1, pii)
    xlsx_path = tmp_path / "cases" / "dp-saas-001" / "outputs" / "diag001" / "02_scorecard.xlsx"
    build_xlsx(result, xlsx_path)

    wb = openpyxl.load_workbook(xlsx_path)
    ws = wb["Scorecard"]
    data_rows = [row for row in ws.iter_rows(min_row=2, values_only=True) if any(c is not None for c in row)]
    expected_dims = 5
    n_sources = len(result.sources)
    assert len(data_rows) == n_sources * expected_dims


def test_resumo_composite_within_tolerance(tmp_path, monkeypatch):
    import openpyxl
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cases" / "dp-saas-001" / "outputs" / "diag001").mkdir(parents=True)

    from shared.generators.builders.diag001_scorecard_pdf import build as build_pdf
    from shared.generators.builders.diag001_scorecard_xlsx import build as build_xlsx
    from shared.generators.builders.diag001_models import PiiCheckReport
    from shared.generators.builders.diag001_vertical_config import get_config

    config = get_config("b2b-saas")
    engagement = _saas_engagement()
    pii = PiiCheckReport(passed=True, detections=[], dpa_confirmed=False)

    result = build_pdf("dp-saas-001", config, engagement, _QUALITY_REPORT, _GATE1, pii)
    xlsx_path = tmp_path / "cases" / "dp-saas-001" / "outputs" / "diag001" / "02_scorecard.xlsx"
    build_xlsx(result, xlsx_path)

    wb = openpyxl.load_workbook(xlsx_path)
    ws_resumo = wb["Resumo"]
    rows = [row for row in ws_resumo.iter_rows(min_row=2, values_only=True) if any(c is not None for c in row)]

    for sr in result.sources:
        matching = [r for r in rows if r[0] == sr.source_name]
        assert len(matching) > 0, f"Source '{sr.source_name}' not found in Resumo sheet"
        xlsx_composite = matching[0][1]
        assert abs(xlsx_composite - sr.composite_score) < 0.01
