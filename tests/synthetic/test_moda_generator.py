"""Schema compliance tests for the moda generator."""

import pandas as pd
import pytest

CONFIG_PATH = "synthetic/config/moda_params.yaml"
GLOBAL_PARAMS = "synthetic/config/global_params.yaml"

REQUIRED_ORDER_COLS = [
    "order_id", "customer_email", "order_date", "order_status",
    "gmv", "product_category", "discount_applied", "first_purchase_category",
]
REQUIRED_ESP_COLS = [
    "customer_email", "event_type", "event_date", "engagement_score",
]


@pytest.fixture(scope="module")
def moda_output(tmp_path_factory):
    from synthetic.generators.moda_generator import ModaGenerator
    out = tmp_path_factory.mktemp("moda_raw")
    gen = ModaGenerator(CONFIG_PATH, seed=42, mode="demo", n_customers=200)
    gen.generate(str(out))
    return out


def test_orders_required_columns(moda_output):
    df = pd.read_csv(moda_output / "orders.csv")
    for col in REQUIRED_ORDER_COLS:
        assert col in df.columns, f"orders.csv missing column: {col}"


def test_orders_order_id_mostly_unique(moda_output):
    df = pd.read_csv(moda_output / "orders.csv")
    # Allow up to 3% duplicate order_ids (injected duplicate_orders ~2%)
    dup_rate = 1 - df["order_id"].nunique() / len(df)
    assert dup_rate < 0.03, f"Duplicate order_id rate {dup_rate:.1%} exceeds 3%"


def test_orders_gmv_positive(moda_output):
    df = pd.read_csv(moda_output / "orders.csv")
    assert (df[df["order_status"] == "completed"]["gmv"] > 0).all()


def test_orders_discount_pct_nullable(moda_output):
    df = pd.read_csv(moda_output / "orders.csv")
    if "discount_pct" in df.columns:
        no_discount = df[df["discount_applied"] == False]
        assert no_discount["discount_pct"].isna().all() or "discount_pct" not in df.columns


def test_orders_category_values(moda_output):
    df = pd.read_csv(moda_output / "orders.csv")
    valid = {"basics", "seasonal", "premium"}
    assert set(df["product_category"].unique()).issubset(valid)


def test_esp_required_columns(moda_output):
    df = pd.read_csv(moda_output / "esp_events.csv")
    for col in REQUIRED_ESP_COLS:
        assert col in df.columns


def test_orders_date_in_range(moda_output):
    import yaml
    with open(GLOBAL_PARAMS) as f:
        gp = yaml.safe_load(f)
    df = pd.read_csv(moda_output / "orders.csv", parse_dates=["order_date"])
    assert (df["order_date"] <= pd.Timestamp(gp["snapshot_date"])).all()
