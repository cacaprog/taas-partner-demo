"""Pandera schemas for B2B SaaS vertical."""

import pandera as pa
from pandera import Column, DataFrameSchema, Check

ACCOUNTS_THRESHOLDS = {
    "mrr_positive_rate": 0.99,
    "history_months_min": 12,
    "status_completeness": 0.99,
    "renewal_date_completeness": 0.90,
}

ACCOUNTS_SCHEMA = DataFrameSchema(
    columns={
        "account_id": Column(str, nullable=False),
        "account_name": Column(str, nullable=False),
        "mrr": Column(float, checks=Check.greater_than(0), nullable=False),
        "plan": Column(str, nullable=False),
        "contract_start": Column(str, nullable=False),
        "renewal_date": Column(str, nullable=True),
        "status": Column(
            str,
            checks=Check.isin(["active", "churned", "paused"]),
            nullable=False,
        ),
        "cs_owner": Column(str, nullable=False),
        "account_segment": Column(
            str,
            checks=Check.isin(["smb", "mid_market", "enterprise"]),
            nullable=False,
        ),
    },
    coerce=True,
    strict=False,
)

PRODUCT_USAGE_SCHEMA = DataFrameSchema(
    columns={
        "account_id": Column(str, nullable=False),
        "event_date": Column(str, nullable=False),
        "login_count": Column(int, checks=Check.greater_than_or_equal_to(0), nullable=False),
        "features_used": Column(int, checks=Check.greater_than_or_equal_to(0), nullable=False),
        "session_duration_min": Column(float, checks=Check.greater_than_or_equal_to(0), nullable=False),
        "support_tickets_opened": Column(int, checks=Check.greater_than_or_equal_to(0), nullable=False),
        "api_calls": Column(int, checks=Check.greater_than_or_equal_to(0), nullable=False),
    },
    coerce=True,
    strict=False,
)

LEADS_SCHEMA = DataFrameSchema(
    columns={
        "lead_id": Column(str, nullable=False),
        "company_name": Column(str, nullable=False),
        "contact_name": Column(str, nullable=False),
        "lead_source": Column(str, nullable=False),
        "demo_requested": Column(bool, nullable=False),
        "free_trial_active": Column(bool, nullable=False),
        "pricing_page_visits": Column(int, checks=Check.greater_than_or_equal_to(0), nullable=False),
        "email_clicks_3d": Column(int, checks=Check.greater_than_or_equal_to(0), nullable=False),
        "converted": Column(bool, nullable=False),
        "conversion_date": Column(str, nullable=True),
        "days_to_conversion": Column(int, nullable=True),
    },
    coerce=True,
    strict=False,
)
