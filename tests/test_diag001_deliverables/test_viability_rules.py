"""Unit tests for diag001_viability ICP rule application."""

import tempfile
from pathlib import Path

import pytest

from shared.generators.builders.diag001_models import EngagementConfig
from shared.generators.builders.diag001_vertical_config import get_config
from shared.generators.builders.diag001_viability import build


def _make_engagement(vertical: str) -> EngagementConfig:
    return EngagementConfig(
        case_id="dp-vtest-001",
        vertical=vertical,
        client_label="Cliente Teste",
        declared_objective="Reduzir churn",
        analyst="Cairo Cananéa",
        engagement_date="2026-06-02",
    )


def _run(vertical: str, quality_report: dict, tmp_path: Path):
    import os
    orig = os.getcwd()
    os.chdir(tmp_path)
    try:
        case_id = "dp-vtest-001"
        (tmp_path / "cases" / case_id / "outputs" / "diag001").mkdir(parents=True)
        config = get_config(vertical)
        engagement = _make_engagement(vertical)
        result = build(case_id, config, engagement, quality_report)
    finally:
        os.chdir(orig)
    return result


def test_ecommerce_guest_checkout_below_60_sets_reten001_yellow(tmp_path):
    qr = {"customer_id_fill_rate": 0.55, "channel_source_fill_rate": 0.80, "history_months": 20.0}
    result = _run("ecommerce-pet", qr, tmp_path)
    reten = next(t for t in result.tasks if t.task_id == "RETEN-001")
    assert reten.status in ("yellow", "red")


def test_ecommerce_guest_checkout_below_40_sets_reten001_red(tmp_path):
    qr = {"customer_id_fill_rate": 0.30, "channel_source_fill_rate": 0.80, "history_months": 20.0}
    result = _run("ecommerce-pet", qr, tmp_path)
    reten = next(t for t in result.tasks if t.task_id == "RETEN-001")
    assert reten.status == "red"


def test_ecommerce_channel_fill_below_70_sets_aquis002_red(tmp_path):
    qr = {"customer_id_fill_rate": 0.80, "channel_source_fill_rate": 0.60, "history_months": 20.0}
    result = _run("ecommerce-pet", qr, tmp_path)
    aquis = next(t for t in result.tasks if t.task_id == "AQUIS-002")
    assert aquis.status == "red"


def test_b2b_saas_absent_product_usage_sets_reten001_yellow(tmp_path):
    qr = {"product_usage_available": 0.0, "history_months": 18.0, "channel_source_fill_rate": 0.85}
    result = _run("b2b-saas", qr, tmp_path)
    reten = next(t for t in result.tasks if t.task_id == "RETEN-001")
    assert reten.status in ("yellow", "red")


def test_all_red_adds_consultoria_recommendation(tmp_path):
    qr = {
        "customer_id_fill_rate": 0.10,
        "channel_source_fill_rate": 0.10,
        "history_months": 1.0,
        "product_usage_available": 0.0,
    }
    result = _run("ecommerce-pet", qr, tmp_path)
    assert result.has_consultoria_recommendation is True


def test_at_least_3_tasks_for_ecommerce(tmp_path):
    qr = {"customer_id_fill_rate": 0.90, "channel_source_fill_rate": 0.90, "history_months": 24.0}
    result = _run("ecommerce-pet", qr, tmp_path)
    assert len(result.tasks) >= 3


def test_at_least_3_tasks_for_b2b_saas(tmp_path):
    qr = {"product_usage_available": 1.0, "history_months": 18.0, "channel_source_fill_rate": 0.90}
    result = _run("b2b-saas", qr, tmp_path)
    assert len(result.tasks) >= 3


def test_viability_json_written(tmp_path):
    import json
    qr = {"customer_id_fill_rate": 0.80, "channel_source_fill_rate": 0.80, "history_months": 20.0}
    _run("ecommerce-pet", qr, tmp_path)
    json_path = tmp_path / "cases" / "dp-vtest-001" / "outputs" / "diag001" / "viability.json"
    assert json_path.exists()
    data = json.loads(json_path.read_text())
    assert len(data["tasks"]) >= 3
