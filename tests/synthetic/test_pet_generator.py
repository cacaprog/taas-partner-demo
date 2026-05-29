"""Schema compliance tests for the pet generator."""

import os
import tempfile
from pathlib import Path

import pandas as pd
import pytest

CONFIG_PATH = "synthetic/config/pet_params.yaml"
PROFILES_PATH = "synthetic/profiles/pet_customer_profiles.yaml"
GLOBAL_PARAMS = "synthetic/config/global_params.yaml"

REQUIRED_ORDER_COLS = [
    "order_id", "customer_email", "order_date", "order_status",
    "gmv", "product_category", "is_subscription",
]
REQUIRED_ESP_COLS = [
    "customer_email", "event_type", "event_date", "engagement_score",
]
REQUIRED_SUB_COLS = [
    "customer_id", "subscription_status", "start_date", "product_category",
]


@pytest.fixture(scope="module")
def pet_output(tmp_path_factory):
    from synthetic.generators.pet_generator import PetGenerator
    out = tmp_path_factory.mktemp("pet_raw")
    gen = PetGenerator(CONFIG_PATH, seed=42, mode="demo", n_customers=300)
    gen.generate(str(out))
    return out


def test_orders_required_columns(pet_output):
    df = pd.read_csv(pet_output / "orders.csv")
    for col in REQUIRED_ORDER_COLS:
        assert col in df.columns, f"orders.csv missing column: {col}"


def test_orders_order_id_unique(pet_output):
    df = pd.read_csv(pet_output / "orders.csv")
    assert df["order_id"].nunique() == len(df), "order_id not unique"


def test_orders_gmv_mostly_positive(pet_output):
    df = pd.read_csv(pet_output / "orders.csv")
    completed = df[df["order_status"] == "completed"]
    # Allow up to 2% negative GMV (injected negative_gmv issue ~0.8%)
    neg_rate = (completed["gmv"] <= 0).mean()
    assert neg_rate < 0.02, f"Too many negative GMV completed orders: {neg_rate:.1%}"


def test_orders_date_in_range(pet_output):
    import yaml
    with open(GLOBAL_PARAMS) as f:
        gp = yaml.safe_load(f)
    df = pd.read_csv(pet_output / "orders.csv", parse_dates=["order_date"])
    assert (df["order_date"] <= pd.Timestamp(gp["snapshot_date"])).all()
    assert (df["order_date"] >= pd.Timestamp(gp["history_start"])).all()


def test_orders_status_values(pet_output):
    df = pd.read_csv(pet_output / "orders.csv")
    valid = {"completed", "cancelled", "refunded"}
    assert set(df["order_status"].unique()).issubset(valid)


def test_esp_required_columns(pet_output):
    df = pd.read_csv(pet_output / "esp_events.csv")
    for col in REQUIRED_ESP_COLS:
        assert col in df.columns, f"esp_events.csv missing column: {col}"


def test_esp_engagement_score_range(pet_output):
    df = pd.read_csv(pet_output / "esp_events.csv")
    assert ((df["engagement_score"] >= 0) & (df["engagement_score"] <= 1)).all()


def test_subscriptions_required_columns(pet_output):
    df = pd.read_csv(pet_output / "subscriptions.csv")
    for col in REQUIRED_SUB_COLS:
        assert col in df.columns, f"subscriptions.csv missing column: {col}"


def test_subscriptions_status_values(pet_output):
    df = pd.read_csv(pet_output / "subscriptions.csv")
    valid = {"active", "paused", "cancelled"}
    # Allow up to 6% invalid values due to injected subscription_status_inconsistency (~4%)
    invalid_rate = (~df["subscription_status"].isin(valid)).mean()
    assert invalid_rate < 0.06, f"Too many invalid subscription statuses: {invalid_rate:.1%}"
