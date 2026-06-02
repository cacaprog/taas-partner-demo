"""Unit tests for diag001_scorecard_pdf composite score logic."""

import json
import tempfile
from pathlib import Path

import pytest

from shared.generators.builders.diag001_models import (
    EngagementConfig,
    PiiCheckReport,
)
from shared.generators.builders.diag001_scorecard_pdf import (
    _composite,
    _derive_dimensions,
    _status,
)
from shared.generators.builders.diag001_vertical_config import get_config


def _make_engagement(**kwargs) -> EngagementConfig:
    defaults = dict(
        case_id="dp-test-001",
        vertical="ecommerce-pet",
        client_label="Cliente Teste",
        declared_objective="Reduzir churn",
        analyst="Cairo Cananéa",
        engagement_date="2026-06-02",
        dpa_confirmed=False,
    )
    defaults.update(kwargs)
    return EngagementConfig(**defaults)


def _clean_pii() -> PiiCheckReport:
    return PiiCheckReport(passed=True, detections=[], dpa_confirmed=False)


_QUALITY_REPORT = {
    "customer_id_fill_rate": 0.85,
    "channel_source_fill_rate": 0.75,
    "history_months": 24.0,
    "gmv_positive_rate": 0.98,
    "total_rows": 5000,
    "gate1_status": "OK",
}

_GATE1 = {
    "checks": [
        {"name": "schema_compliance", "passed": True},
        {"name": "negative_gmv", "passed": True},
        {"name": "duplicate_order_ids", "passed": True},
    ]
}


def test_composite_formula_equal_weights():
    engagement = _make_engagement()
    dims = _derive_dimensions("orders.csv", _QUALITY_REPORT, _GATE1, _clean_pii(), engagement.dimension_weights)
    composite = _composite(dims)
    expected = round(sum(d.score * d.weight for d in dims.values()), 1)
    assert abs(composite - expected) < 0.01


def test_composite_with_custom_weights():
    weights = {
        "completude": 0.30,
        "consistencia": 0.30,
        "temporalidade": 0.20,
        "granularidade": 0.10,
        "lgpd_conformidade": 0.10,
    }
    engagement = _make_engagement(dimension_weights=weights)
    dims = _derive_dimensions("orders.csv", _QUALITY_REPORT, _GATE1, _clean_pii(), weights)
    composite = _composite(dims)
    manual = round(sum(d.score * d.weight for d in dims.values()), 1)
    assert abs(composite - manual) < 0.01


def test_lgpd_score_100_for_clean_data():
    engagement = _make_engagement()
    pii = _clean_pii()
    dims = _derive_dimensions("orders.csv", _QUALITY_REPORT, _GATE1, pii, engagement.dimension_weights)
    assert dims["lgpd_conformidade"].score == 100


def test_lgpd_score_0_for_pii_without_dpa():
    from shared.generators.builders.diag001_models import PiiDetection
    pii = PiiCheckReport(
        passed=False,
        detections=[PiiDetection(pattern_type="cpf", location="orders.csv::doc", sample="123.456.789-00")],
        dpa_confirmed=False,
    )
    engagement = _make_engagement()
    dims = _derive_dimensions("orders.csv", _QUALITY_REPORT, _GATE1, pii, engagement.dimension_weights)
    assert dims["lgpd_conformidade"].score == 0


def test_lgpd_score_80_for_dpa_confirmed():
    pii = PiiCheckReport(passed=True, detections=[], dpa_confirmed=True)
    engagement = _make_engagement()
    dims = _derive_dimensions("orders.csv", _QUALITY_REPORT, _GATE1, pii, engagement.dimension_weights)
    assert dims["lgpd_conformidade"].score == 80


def test_status_ok_at_85():
    assert _status(85) == "ok"
    assert _status(100) == "ok"


def test_status_warning_at_65():
    assert _status(65) == "warning"
    assert _status(84.9) == "warning"


def test_status_blocked_below_65():
    assert _status(64.9) == "blocked"
    assert _status(0) == "blocked"


def test_scorecard_full_json_schema(tmp_path, monkeypatch):
    import os
    monkeypatch.chdir(tmp_path)

    case_id = "dp-schema-test"
    (tmp_path / "cases" / case_id / "outputs" / "diag001").mkdir(parents=True)
    (tmp_path / "cases" / case_id / "data" / "raw").mkdir(parents=True)

    from shared.generators.builders.diag001_scorecard_pdf import build
    engagement = _make_engagement(case_id=case_id)
    config = get_config("ecommerce-pet")
    result = build(case_id, config, engagement, _QUALITY_REPORT, _GATE1, _clean_pii())

    json_path = tmp_path / "cases" / case_id / "outputs" / "diag001" / "scorecard_full.json"
    assert json_path.exists()
    data = json.loads(json_path.read_text())
    assert "composite_score" in data
    assert "sources" in data
    assert len(data["sources"]) > 0
    for source in data["sources"]:
        assert len(source["dimensions"]) == 5
        for dim_name in ["completude", "consistencia", "temporalidade", "granularidade", "lgpd_conformidade"]:
            assert dim_name in source["dimensions"]
