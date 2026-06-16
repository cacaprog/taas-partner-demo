"""Pandera schema tests for e-commerce and SaaS verticals."""

import pandas as pd
import pandera as pa
import pytest


def test_orders_schema_accepts_valid_data():
    from shared.schemas.ecomm_orders import ORDERS_SCHEMA
    df = pd.DataFrame({
        "order_id": ["o1", "o2"],
        "customer_email": ["a@b.com", "c@d.com"],
        "order_date": pd.to_datetime(["2024-01-01", "2024-06-01"]),
        "order_status": ["completed", "cancelled"],
        "gmv": [100.0, 50.0],
        "product_category": ["food", "treats"],
    })
    ORDERS_SCHEMA.validate(df)  # should not raise


def test_orders_schema_rejects_invalid_status():
    from shared.schemas.ecomm_orders import ORDERS_SCHEMA
    df = pd.DataFrame({
        "order_id": ["o1"],
        "customer_email": ["a@b.com"],
        "order_date": pd.to_datetime(["2024-01-01"]),
        "order_status": ["INVALID_STATUS"],
        "gmv": [100.0],
        "product_category": ["food"],
    })
    with pytest.raises(pa.errors.SchemaError):
        ORDERS_SCHEMA.validate(df)


def test_orders_schema_rejects_missing_email():
    from shared.schemas.ecomm_orders import ORDERS_SCHEMA
    df = pd.DataFrame({
        "order_id": ["o1"],
        "order_date": pd.to_datetime(["2024-01-01"]),
        "order_status": ["completed"],
        "gmv": [100.0],
        "product_category": ["food"],
    })
    with pytest.raises(pa.errors.SchemaError):
        ORDERS_SCHEMA.validate(df)


def test_esp_schema_rejects_invalid_event_type():
    from shared.schemas.ecomm_orders import ESP_EVENTS_SCHEMA
    df = pd.DataFrame({
        "customer_email": ["a@b.com"],
        "event_type": ["UNKNOWN_EVENT"],
        "event_date": pd.to_datetime(["2024-01-01"]),
    })
    with pytest.raises(pa.errors.SchemaError):
        ESP_EVENTS_SCHEMA.validate(df)


def test_accounts_schema_rejects_negative_mrr():
    from shared.schemas.saas_accounts import ACCOUNTS_SCHEMA
    df = pd.DataFrame({
        "account_id": ["a1"],
        "account_name": ["Acme"],
        "mrr": [-500.0],
        "plan": ["starter"],
        "contract_start": ["2024-01-01"],
        "status": ["active"],
        "cs_owner": ["Ana Lima"],
        "account_segment": ["smb"],
    })
    with pytest.raises(pa.errors.SchemaError):
        ACCOUNTS_SCHEMA.validate(df)


def test_accounts_schema_rejects_invalid_status():
    from shared.schemas.saas_accounts import ACCOUNTS_SCHEMA
    df = pd.DataFrame({
        "account_id": ["a1"],
        "account_name": ["Acme"],
        "mrr": [1000.0],
        "plan": ["starter"],
        "contract_start": ["2024-01-01"],
        "status": ["expired"],
        "cs_owner": ["Ana Lima"],
        "account_segment": ["smb"],
    })
    with pytest.raises(pa.errors.SchemaError):
        ACCOUNTS_SCHEMA.validate(df)
