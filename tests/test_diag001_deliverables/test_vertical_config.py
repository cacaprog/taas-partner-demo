"""Unit tests for diag001_vertical_config."""

import pytest

from shared.generators.builders.diag001_vertical_config import get_config, VerticalConfig


def test_ecommerce_pet_returns_valid_config():
    config = get_config("ecommerce-pet")
    assert isinstance(config, VerticalConfig)
    assert config.vertical == "ecommerce-pet"
    assert len(config.catalog_tasks) >= 3
    assert config.customer_id_fill_min > 0


def test_ecommerce_moda_returns_valid_config():
    config = get_config("ecommerce-moda")
    assert isinstance(config, VerticalConfig)
    assert config.vertical == "ecommerce-moda"


def test_b2b_saas_returns_valid_config():
    config = get_config("b2b-saas")
    assert isinstance(config, VerticalConfig)
    assert config.vertical == "b2b-saas"
    assert len(config.catalog_tasks) >= 3


def test_unknown_vertical_raises_value_error():
    with pytest.raises(ValueError, match="Unknown vertical"):
        get_config("unknown-vertical")


def test_ecommerce_config_has_guest_checkout_rule():
    config = get_config("ecommerce-pet")
    metrics = {r.metric for r in config.viability_rules}
    assert "customer_id_fill_rate" in metrics, "E-commerce should have guest checkout threshold rule"


def test_b2b_saas_config_has_mrr_sync_field():
    config = get_config("b2b-saas")
    fields_text = " ".join(config.icp_specific_fields).lower()
    assert "mrr" in fields_text, "B2B SaaS config should mention MRR synchronization"


def test_ecommerce_config_has_aquis002_channel_rule():
    config = get_config("ecommerce-pet")
    channel_rules = [r for r in config.viability_rules if r.metric == "channel_source_fill_rate"]
    assert len(channel_rules) > 0, "E-commerce should have a channel_source rule for AQUIS-002"


def test_b2b_saas_config_has_product_usage_rule():
    config = get_config("b2b-saas")
    usage_rules = [r for r in config.viability_rules if r.metric == "product_usage_available"]
    assert len(usage_rules) > 0, "B2B SaaS should have a product_usage_available rule"


def test_all_viability_rules_have_valid_statuses():
    for vertical in ["ecommerce-pet", "ecommerce-moda", "b2b-saas"]:
        config = get_config(vertical)
        for rule in config.viability_rules:
            assert rule.result_status in ("yellow", "red"), (
                f"Rule for {rule.task_id} in {vertical} has invalid status: {rule.result_status}"
            )
