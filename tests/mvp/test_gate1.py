"""Gate 1 — Input Validation tests."""

import json
import pandas as pd
import pytest
from datetime import datetime, timedelta


@pytest.fixture
def valid_orders():
    today = pd.Timestamp("2026-05-01")
    start = pd.Timestamp("2023-11-01")
    dates = pd.date_range(start, today, periods=1000)
    return pd.DataFrame({
        "order_id": [f"ord-{i}" for i in range(1000)],
        "customer_id": [f"cust-{i}" if i < 800 else None for i in range(1000)],  # 80% fill
        "customer_email": [f"user{i}@test.com" for i in range(1000)],
        "order_date": dates,
        "order_status": ["completed"] * 940 + ["cancelled"] * 40 + ["refunded"] * 20,
        "gmv": [100.0] * 1000,
        "product_category": ["food"] * 1000,
        "channel_source": [f"channel-{i % 5}" for i in range(1000)],
    })


def test_schema_compliance_passes_valid_data(valid_orders):
    from shared.validators.gate1 import check_schema_compliance
    result = check_schema_compliance(valid_orders, "dp-pet-001")
    assert result["passed"] is True


def test_schema_compliance_fails_missing_column(valid_orders):
    from shared.validators.gate1 import check_schema_compliance
    bad_df = valid_orders.drop(columns=["customer_email"])
    result = check_schema_compliance(bad_df, "dp-pet-001")
    assert result["passed"] is False
    assert "customer_email" in str(result.get("errors", ""))


def test_customer_id_fill_rate_passes_above_threshold(valid_orders):
    from shared.validators.gate1 import check_customer_id_fill_rate
    result = check_customer_id_fill_rate(valid_orders)
    assert result["passed"] is True
    assert result["value"] == pytest.approx(0.80, abs=0.01)


def test_customer_id_fill_rate_fails_below_threshold():
    from shared.validators.gate1 import check_customer_id_fill_rate
    df = pd.DataFrame({
        "customer_id": [None] * 700 + [f"c{i}" for i in range(300)],
        "order_id": [f"o{i}" for i in range(1000)],
    })
    result = check_customer_id_fill_rate(df)
    assert result["passed"] is False
    assert result["value"] < 0.60


def test_history_months_passes_18_plus():
    from shared.validators.gate1 import check_history_months
    start = pd.Timestamp("2023-11-01")
    end = pd.Timestamp("2026-05-01")
    dates = pd.date_range(start, end, periods=100)
    df = pd.DataFrame({"order_date": dates})
    result = check_history_months(df, "order_date")
    assert result["passed"] is True
    assert result["value"] >= 18


def test_history_months_blocks_below_12():
    from shared.validators.gate1 import check_history_months
    start = pd.Timestamp("2025-07-01")
    end = pd.Timestamp("2026-05-01")
    dates = pd.date_range(start, end, periods=50)
    df = pd.DataFrame({"order_date": dates})
    result = check_history_months(df, "order_date")
    assert result["passed"] is False
    assert result.get("blocking") is True


def test_duplicate_order_ids_flags_duplicates():
    from shared.validators.gate1 import check_duplicate_order_ids
    df = pd.DataFrame({"order_id": ["a", "b", "a", "c"]})
    result = check_duplicate_order_ids(df)
    assert result["passed"] is False
    assert result["n_duplicates"] == 1


def test_duplicate_order_ids_passes_unique():
    from shared.validators.gate1 import check_duplicate_order_ids
    df = pd.DataFrame({"order_id": ["a", "b", "c"]})
    result = check_duplicate_order_ids(df)
    assert result["passed"] is True


def test_negative_gmv_flags_negatives():
    from shared.validators.gate1 import check_negative_gmv
    df = pd.DataFrame({"gmv": [100.0, -5.0, 200.0, 0.0, -1.0]})
    result = check_negative_gmv(df)
    assert result["passed"] is False
    assert result["n_negative"] == 2


def test_negative_gmv_passes_all_positive():
    from shared.validators.gate1 import check_negative_gmv
    df = pd.DataFrame({"gmv": [100.0, 200.0, 50.0]})
    result = check_negative_gmv(df)
    assert result["passed"] is True
