"""Integration tests for diag001_viability builder."""

import json
from pathlib import Path


def _saas_engagement():
    from shared.generators.builders.diag001_models import EngagementConfig
    return EngagementConfig(
        case_id="dp-saas-001",
        vertical="b2b-saas",
        client_label="SaaS Parceiro",
        declared_objective="Reduzir churn de contratos",
        analyst="Cairo Cananéa",
        engagement_date="2026-06-02",
    )


def test_viability_json_written_correctly(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cases" / "dp-saas-001" / "outputs" / "diag001").mkdir(parents=True)

    from shared.generators.builders.diag001_viability import build
    from shared.generators.builders.diag001_vertical_config import get_config

    config = get_config("b2b-saas")
    engagement = _saas_engagement()
    quality_report = {
        "product_usage_available": 0.0,
        "history_months": 16.0,
        "channel_source_fill_rate": 0.85,
    }
    result = build("dp-saas-001", config, engagement, quality_report)

    json_path = tmp_path / "cases" / "dp-saas-001" / "outputs" / "diag001" / "viability.json"
    assert json_path.exists()
    data = json.loads(json_path.read_text())
    assert data["case_id"] == "dp-saas-001"
    assert len(data["tasks"]) >= 3
    task_ids = [t["task_id"] for t in data["tasks"]]
    assert "RETEN-001" in task_ids


def test_consultoria_absent_when_green_task_exists(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cases" / "dp-saas-001" / "outputs" / "diag001").mkdir(parents=True)

    from shared.generators.builders.diag001_viability import build
    from shared.generators.builders.diag001_vertical_config import get_config

    config = get_config("b2b-saas")
    engagement = _saas_engagement()
    quality_report = {
        "product_usage_available": 1.0,
        "history_months": 18.0,
        "channel_source_fill_rate": 0.90,
    }
    result = build("dp-saas-001", config, engagement, quality_report)
    green_tasks = [t for t in result.tasks if t.status == "green"]
    assert len(green_tasks) > 0
    assert result.has_consultoria_recommendation is False


def test_mrr_mismatch_marks_affected_tasks_yellow(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cases" / "dp-saas-001" / "outputs" / "diag001").mkdir(parents=True)

    from shared.generators.builders.diag001_viability import build
    from shared.generators.builders.diag001_vertical_config import get_config

    config = get_config("b2b-saas")
    engagement = _saas_engagement()
    quality_report = {
        "product_usage_available": 1.0,
        "history_months": 8.0,
        "channel_source_fill_rate": 0.90,
    }
    result = build("dp-saas-001", config, engagement, quality_report)
    reten = next(t for t in result.tasks if t.task_id == "RETEN-001")
    assert reten.status in ("yellow", "red")
