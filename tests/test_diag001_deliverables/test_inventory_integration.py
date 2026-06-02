"""Integration test for diag001_inventory builder against dp-pet-001 fixture."""

import shutil
from pathlib import Path

import pytest

from shared.generators.builders.diag001_models import DataSource, EngagementConfig, FieldInfo
from shared.generators.builders.diag001_vertical_config import get_config
from shared.generators.builders.diag001_inventory import build


def _pet_engagement() -> EngagementConfig:
    return EngagementConfig(
        case_id="dp-pet-001",
        vertical="ecommerce-pet",
        client_label="Petshop Parceiro",
        declared_objective="Aumentar taxa de recompra e reduzir churn de assinantes",
        analyst="Cairo Cananéa",
        engagement_date="2026-06-02",
    )


def _pet_sources() -> list[DataSource]:
    return [
        DataSource(
            source_name="orders.csv",
            system_type="transactional",
            data_format="CSV",
            estimated_rows=45000,
            update_frequency="daily",
            history_months=22.0,
            fields=[
                FieldInfo("order_id", "string", 1.0, True),
                FieldInfo("customer_id", "string", 0.82, True),
                FieldInfo("order_date", "datetime", 1.0, True),
                FieldInfo("gmv", "float", 0.99, True),
                FieldInfo("channel_source", "string", 0.74, True),
            ],
        ),
        DataSource(
            source_name="esp_events.csv",
            system_type="ESP",
            data_format="CSV",
            estimated_rows=120000,
            update_frequency="weekly",
            history_months=18.0,
            fields=[
                FieldInfo("customer_id", "string", 0.90, True),
                FieldInfo("event_type", "string", 1.0, True),
                FieldInfo("event_date", "datetime", 1.0, True),
            ],
        ),
    ]


def test_inventory_md_generated_for_dp_pet_001(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cases" / "dp-pet-001" / "outputs" / "diag001").mkdir(parents=True)

    config = get_config("ecommerce-pet")
    engagement = _pet_engagement()
    sources = _pet_sources()

    md_path = build("dp-pet-001", config, engagement, sources)

    assert md_path.exists(), "01_inventory_report.md should be created"
    content = md_path.read_text()
    assert "orders.csv" in content
    assert "esp_events.csv" in content
    assert "Petshop Parceiro" in content


def test_inventory_pdf_attempted_or_warned(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cases" / "dp-pet-001" / "outputs" / "diag001").mkdir(parents=True)

    config = get_config("ecommerce-pet")
    engagement = _pet_engagement()
    sources = _pet_sources()

    build("dp-pet-001", config, engagement, sources)

    pdf_path = tmp_path / "cases" / "dp-pet-001" / "outputs" / "diag001" / "01_inventory_report.pdf"
    captured = capsys.readouterr()
    assert pdf_path.exists() or "[WARN]" in captured.out, (
        "Either PDF should exist or a [WARN] about pandoc should be logged"
    )
