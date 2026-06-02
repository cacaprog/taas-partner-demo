"""Unit tests for diag001_inventory builder."""

import pytest

from shared.generators.builders.diag001_models import DataSource, EngagementConfig, FieldInfo
from shared.generators.builders.diag001_vertical_config import get_config


def _make_ecomm_engagement() -> EngagementConfig:
    return EngagementConfig(
        case_id="dp-inv-test",
        vertical="ecommerce-pet",
        client_label="Cliente Pet",
        declared_objective="Aumentar recompra",
        analyst="Cairo Cananéa",
        engagement_date="2026-06-02",
    )


def _make_saas_engagement() -> EngagementConfig:
    return EngagementConfig(
        case_id="dp-inv-test",
        vertical="b2b-saas",
        client_label="Cliente SaaS",
        declared_objective="Reduzir churn",
        analyst="Cairo Cananéa",
        engagement_date="2026-06-02",
    )


def _make_source(name: str) -> DataSource:
    return DataSource(
        source_name=name,
        system_type="transactional",
        data_format="CSV",
        estimated_rows=10000,
        update_frequency="daily",
        history_months=24.0,
        fields=[
            FieldInfo("customer_id", "string", 0.85, True),
            FieldInfo("order_date", "datetime", 1.0, True),
        ],
    )


def test_ecommerce_variant_includes_icp_specific_fields(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cases" / "dp-inv-test" / "outputs" / "diag001").mkdir(parents=True)

    from shared.generators.builders.diag001_inventory import build
    config = get_config("ecommerce-pet")
    engagement = _make_ecomm_engagement()
    sources = [_make_source("orders.csv")]
    md_path = build("dp-inv-test", config, engagement, sources)
    content = md_path.read_text()
    assert "guest checkout" in content.lower() or "icp" in content.lower()


def test_b2b_saas_variant_includes_crm_fields(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cases" / "dp-inv-test" / "outputs" / "diag001").mkdir(parents=True)

    from shared.generators.builders.diag001_inventory import build
    config = get_config("b2b-saas")
    engagement = _make_saas_engagement()
    sources = [_make_source("accounts.csv")]
    md_path = build("dp-inv-test", config, engagement, sources)
    content = md_path.read_text()
    assert "mrr" in content.lower() or "account" in content.lower()


def test_markdown_contains_all_source_names(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cases" / "dp-inv-test" / "outputs" / "diag001").mkdir(parents=True)

    from shared.generators.builders.diag001_inventory import build
    config = get_config("ecommerce-pet")
    engagement = _make_ecomm_engagement()
    sources = [_make_source("orders.csv"), _make_source("esp_events.csv")]
    md_path = build("dp-inv-test", config, engagement, sources)
    content = md_path.read_text()
    assert "orders.csv" in content
    assert "esp_events.csv" in content


def test_empty_sources_raises_value_error(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cases" / "dp-inv-test" / "outputs" / "diag001").mkdir(parents=True)

    from shared.generators.builders.diag001_inventory import build
    config = get_config("ecommerce-pet")
    engagement = _make_ecomm_engagement()
    with pytest.raises(ValueError, match="No data sources"):
        build("dp-inv-test", config, engagement, [])


def test_inventory_md_file_created(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cases" / "dp-inv-test" / "outputs" / "diag001").mkdir(parents=True)

    from shared.generators.builders.diag001_inventory import build
    config = get_config("ecommerce-pet")
    engagement = _make_ecomm_engagement()
    sources = [_make_source("orders.csv")]
    md_path = build("dp-inv-test", config, engagement, sources)
    assert md_path.exists()
    assert md_path.name == "01_inventory_report.md"
