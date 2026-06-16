"""End-to-end integration test for diag001_deliverables pipeline."""

import csv
import json
import shutil
from datetime import datetime, timedelta
from pathlib import Path

import pytest


def _write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _setup_saas_case(tmp_path: Path) -> None:
    """Set up dp-saas-001 with minimal raw data for the pipeline.

    Gate 1 for b2b-saas requires: account_id, account_name, mrr, plan,
    contract_start, status — and contract_start spanning ≥ 12 months.
    """
    case_root = tmp_path / "cases" / "dp-saas-001"
    raw = case_root / "data" / "raw"
    raw.mkdir(parents=True)

    from datetime import date, timedelta
    base = date(2024, 1, 1)
    accounts = [
        {
            "account_id": f"ACC-{i:04d}",
            "account_name": f"Empresa {i:04d}",
            "mrr": 1000 + i * 100,
            "plan": "pro",
            "contract_start": (base + timedelta(days=i * 10)).isoformat(),
            "status": "active",
        }
        for i in range(50)
    ]
    _write_csv(raw / "accounts.csv", accounts)

    usage = [
        {"account_id": f"ACC-{i:04d}", "event_date": "2025-06-01", "event_type": "login"}
        for i in range(50)
    ]
    _write_csv(raw / "product_usage.csv", usage)

    leads = [
        {
            "lead_id": f"L-{i:04d}",
            "account_id": f"ACC-{i:04d}",
            "lead_source": "inbound",
            "lifecycle_stage": "customer",
            "close_date": "2024-01-15",
            "mrr": 1000 + i * 100,
        }
        for i in range(50)
    ]
    _write_csv(raw / "leads.csv", leads)


def test_full_pipeline_generates_viability_json(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _setup_saas_case(tmp_path)

    from shared.pipeline.diag001_deliverables import run

    manifest = run(
        case_id="dp-saas-001",
        vertical="b2b-saas",
        engagement_config={
            "client_label": "SaaS Parceiro Teste",
            "declared_objective": "Reduzir churn de contratos",
            "dpa_confirmed": False,
        },
    )

    viability_json = tmp_path / "cases" / "dp-saas-001" / "outputs" / "diag001" / "viability.json"
    assert viability_json.exists(), "viability.json must be written"
    data = json.loads(viability_json.read_text())
    assert len(data["tasks"]) >= 3


def test_full_pipeline_generates_scorecard_xlsx_with_two_sheets(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _setup_saas_case(tmp_path)

    from shared.pipeline.diag001_deliverables import run
    import openpyxl

    run(
        case_id="dp-saas-001",
        vertical="b2b-saas",
        engagement_config={"client_label": "Test", "declared_objective": "Reduzir churn", "dpa_confirmed": False},
    )

    xlsx_path = tmp_path / "cases" / "dp-saas-001" / "outputs" / "diag001" / "02_scorecard.xlsx"
    assert xlsx_path.exists(), "02_scorecard.xlsx must be generated"
    wb = openpyxl.load_workbook(xlsx_path)
    assert "Scorecard" in wb.sheetnames
    assert "Resumo" in wb.sheetnames


def test_full_pipeline_generates_pptx_with_5_slides(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _setup_saas_case(tmp_path)

    from shared.pipeline.diag001_deliverables import run
    from pptx import Presentation

    run(
        case_id="dp-saas-001",
        vertical="b2b-saas",
        engagement_config={"client_label": "Test", "declared_objective": "Reduzir churn", "dpa_confirmed": False},
    )

    pptx_path = tmp_path / "cases" / "dp-saas-001" / "outputs" / "diag001" / "04_roadmap.pptx"
    assert pptx_path.exists(), "04_roadmap.pptx must be generated"
    prs = Presentation(str(pptx_path))
    assert len(prs.slides) == 5


def test_gate4_check_returns_ok_or_warning_after_pipeline(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _setup_saas_case(tmp_path)

    from shared.pipeline.diag001_deliverables import run
    from shared.validators.gate4 import check_diag001_deliverables

    run(
        case_id="dp-saas-001",
        vertical="b2b-saas",
        engagement_config={"client_label": "Test", "declared_objective": "Reduzir churn", "dpa_confirmed": False},
    )

    result = check_diag001_deliverables("dp-saas-001")
    assert result["status"] in ("OK", "WARNING"), (
        f"Gate 4 check should be OK or WARNING after full pipeline. Got: {result}"
    )


def test_manifest_json_written(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _setup_saas_case(tmp_path)

    from shared.pipeline.diag001_deliverables import run

    manifest = run(
        case_id="dp-saas-001",
        vertical="b2b-saas",
        engagement_config={"client_label": "Test", "declared_objective": "Reduzir churn", "dpa_confirmed": False},
    )

    manifest_path = tmp_path / "cases" / "dp-saas-001" / "outputs" / "diag001" / "manifest.json"
    assert manifest_path.exists()
    data = json.loads(manifest_path.read_text())
    assert data["case_id"] == "dp-saas-001"
    assert data["task_id"] == "DIAG-001"
    assert data["schema_version"] == "1.0"
    assert isinstance(data["artifacts"], list)
