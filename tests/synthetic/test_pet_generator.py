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


# ── Channel differentiation fixtures (larger n for statistical stability) ──────

@pytest.fixture(scope="module")
def pet_output_500(tmp_path_factory):
    from synthetic.generators.pet_generator import PetGenerator
    out = tmp_path_factory.mktemp("pet_ch500")
    gen = PetGenerator(CONFIG_PATH, seed=42, mode="demo", n_customers=500)
    gen.generate(str(out))
    return out


@pytest.fixture(scope="module")
def pet_output_1000(tmp_path_factory):
    from synthetic.generators.pet_generator import PetGenerator
    out = tmp_path_factory.mktemp("pet_ch1000")
    gen = PetGenerator(CONFIG_PATH, seed=42, mode="demo", n_customers=1000)
    gen.generate(str(out))
    return out


# ── T006: US1 — LTV differentiation (SC-002) ──────────────────────────────────

def test_channel_ltv_differentiation(pet_output_500):
    df = pd.read_csv(pet_output_500 / "orders.csv")
    completed = df[df["order_status"] == "completed"]
    mean_gmv = completed.groupby("channel_source")["gmv"].mean()
    assert "referral" in mean_gmv.index and "tiktok" in mean_gmv.index, (
        "referral and tiktok channels must be present in orders.csv"
    )
    ratio = mean_gmv["referral"] / mean_gmv["tiktok"]
    assert ratio >= 1.5, (
        f"LTV ratio referral/tiktok should be >= 1.5 (SC-002), got {ratio:.2f}"
    )


# ── T007: US1 — Frequency differentiation ─────────────────────────────────────

def test_channel_frequency_differentiation(pet_output_500):
    df = pd.read_csv(pet_output_500 / "orders.csv")
    completed = df[df["order_status"] == "completed"]
    orders_per_customer = (
        completed.groupby(["channel_source", "customer_id"]).size().reset_index(name="n_orders")
    )
    mean_orders = orders_per_customer.groupby("channel_source")["n_orders"].mean()
    assert "referral" in mean_orders.index and "tiktok" in mean_orders.index
    ratio = mean_orders["referral"] / mean_orders["tiktok"]
    assert ratio >= 1.2, (
        f"Order frequency ratio referral/tiktok should be >= 1.2, got {ratio:.2f}"
    )


# ── T008: US2 — Volume concentration (SC-005 prerequisite) ────────────────────

def test_channel_volume_concentration(pet_output):
    df = pd.read_csv(pet_output / "orders.csv")
    customers_per_channel = df.groupby("channel_source")["customer_id"].nunique()
    total = customers_per_channel.sum()
    gs_meta = (
        customers_per_channel.get("google_search", 0) + customers_per_channel.get("meta", 0)
    ) / total
    ref_org = (
        customers_per_channel.get("referral", 0) + customers_per_channel.get("organic", 0)
    ) / total
    assert 0.40 <= gs_meta <= 0.60, (
        f"google_search + meta share should be 40–60%, got {gs_meta:.1%}"
    )
    assert 0.08 <= ref_org <= 0.25, (
        f"referral + organic share should be 8–25%, got {ref_org:.1%}"
    )


# ── T010: US3 — Churn differentiation via lifetime order count ─────────────────

def test_channel_churn_differentiation(pet_output_1000):
    df = pd.read_csv(pet_output_1000 / "orders.csv")
    lifetime_orders = df.groupby(["channel_source", "customer_id"]).size().reset_index(name="n_orders")
    mean_lifetime = lifetime_orders.groupby("channel_source")["n_orders"].mean()
    assert "referral" in mean_lifetime.index and "tiktok" in mean_lifetime.index
    ratio = mean_lifetime["referral"] / mean_lifetime["tiktok"]
    assert ratio >= 1.3, (
        f"Lifetime orders ratio referral/tiktok should be >= 1.3 (churn proxy, SC-003), got {ratio:.2f}"
    )


# ── T011: Determinism (SC-006) ─────────────────────────────────────────────────

def test_generator_determinism(tmp_path):
    from synthetic.generators.pet_generator import PetGenerator
    out1 = tmp_path / "run1"
    out2 = tmp_path / "run2"
    for out in (out1, out2):
        gen = PetGenerator(CONFIG_PATH, seed=42, mode="demo", n_customers=300)
        gen.generate(str(out))
    df1 = pd.read_csv(out1 / "orders.csv")
    df2 = pd.read_csv(out2 / "orders.csv")
    assert len(df1) == len(df2), "Row counts differ between runs"
    assert (df1["gmv"].values == df2["gmv"].values).all(), "GMV values differ between runs"
    assert (df1["order_id"].values == df2["order_id"].values).all(), "order_ids differ between runs"
