"""Pandera schemas for e-commerce vertical (Pet + Moda)."""

import pandera as pa
from pandera import Column, DataFrameSchema, Check

ORDERS_THRESHOLDS = {
    "customer_id_fill_rate": 0.60,
    "order_date_completeness": 0.99,
    "gmv_positive_rate": 0.98,
    "history_months_min": 18,
    "history_months_hard_block": 12,
    "channel_source_fill_rate": 0.70,
}

ESP_THRESHOLDS = {
    "history_months_min": 12,
    "customer_id_fill_rate": 0.80,
}

ORDERS_SCHEMA = DataFrameSchema(
    columns={
        "order_id": Column(str, nullable=False),
        "customer_email": Column(str, nullable=False),
        "order_date": Column("datetime64[ns]", nullable=False),
        "order_status": Column(
            str,
            checks=Check.isin(["completed", "cancelled", "refunded"]),
            nullable=False,
        ),
        "gmv": Column(float, nullable=False),
        "product_category": Column(str, nullable=False),
        "customer_id": Column(str, nullable=True, required=False),
        "channel_source": Column(str, nullable=True, required=False),
        "is_subscription": Column(bool, nullable=True, required=False),
        "utm_source": Column(str, nullable=True, required=False),
    },
    coerce=True,
    strict=False,
)

ESP_EVENTS_SCHEMA = DataFrameSchema(
    columns={
        "customer_email": Column(str, nullable=False),
        "event_type": Column(
            str,
            checks=Check.isin(["open", "click", "purchase_trigger", "unsubscribe"]),
            nullable=False,
        ),
        "event_date": Column("datetime64[ns]", nullable=False),
        "customer_id": Column(str, nullable=True),
        "campaign_id": Column(str, nullable=True),
        "engagement_score": Column(
            float,
            checks=[Check.greater_than_or_equal_to(0.0), Check.less_than_or_equal_to(1.0)],
            nullable=True,
        ),
    },
    coerce=True,
    strict=False,
)
