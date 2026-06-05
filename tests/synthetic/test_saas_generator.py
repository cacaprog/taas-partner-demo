"""Schema compliance and statistical tests for the SaaS generator."""

import pandas as pd
import pytest

CONFIG_PATH = "synthetic/config/saas_params.yaml"

REQUIRED_ACCOUNT_COLS = [
    "account_id", "account_name", "mrr", "plan",
    "contract_start", "status", "cs_owner", "account_segment",
]
REQUIRED_USAGE_COLS = [
    "account_id", "event_date", "login_count", "features_used",
    "session_duration_min", "support_tickets_opened", "api_calls",
]
REQUIRED_LEAD_COLS = [
    "lead_id", "company_name", "contact_name", "lead_source",
    "demo_requested", "free_trial_active", "pricing_page_visits",
    "email_clicks_3d", "converted",
]


@pytest.fixture(scope="module")
def saas_output(tmp_path_factory):
    from synthetic.generators.saas_generator import SaasGenerator
    out = tmp_path_factory.mktemp("saas_raw")
    gen = SaasGenerator(CONFIG_PATH, seed=42, mode="demo")
    gen.generate(str(out))
    return out


def test_accounts_required_columns(saas_output):
    df = pd.read_csv(saas_output / "accounts.csv")
    for col in REQUIRED_ACCOUNT_COLS:
        assert col in df.columns, f"accounts.csv missing: {col}"


def test_accounts_mrr_positive(saas_output):
    df = pd.read_csv(saas_output / "accounts.csv")
    assert (df["mrr"] > 0).all()


def test_accounts_status_values(saas_output):
    df = pd.read_csv(saas_output / "accounts.csv")
    valid = {"active", "churned", "paused"}
    assert set(df["status"].unique()).issubset(valid)


def test_accounts_segment_distribution(saas_output):
    df = pd.read_csv(saas_output / "accounts.csv")
    dist = df["account_segment"].value_counts(normalize=True)
    assert 0.55 <= dist.get("smb", 0) <= 0.70, f"SMB weight out of range: {dist.get('smb'):.2f}"


def test_usage_required_columns(saas_output):
    df = pd.read_csv(saas_output / "product_usage.csv")
    for col in REQUIRED_USAGE_COLS:
        assert col in df.columns


def test_usage_non_negative(saas_output):
    df = pd.read_csv(saas_output / "product_usage.csv")
    assert (df["login_count"] >= 0).all()
    assert (df["features_used"] >= 0).all()


def test_leads_required_columns(saas_output):
    df = pd.read_csv(saas_output / "leads.csv")
    for col in REQUIRED_LEAD_COLS:
        assert col in df.columns


def test_leads_conversion_rate(saas_output):
    df = pd.read_csv(saas_output / "leads.csv")
    rate = df["converted"].mean()
    assert 0.07 <= rate <= 0.18, f"Conversion rate {rate:.3f} outside 7–18%"


def test_lead_verticals_are_realistic(saas_output):
    from synthetic.generators.saas_generator import _SAAS_VERTICALS
    df = pd.read_csv(saas_output / "leads.csv")
    unknown = set(df["vertical"].unique()) - set(_SAAS_VERTICALS)
    assert not unknown, f"Unknown verticals in leads.csv: {unknown}"
