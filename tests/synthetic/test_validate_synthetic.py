"""Injection rate and issue discovery tests for validate_synthetic.py."""

import json
import pytest


CONFIG_PET  = "synthetic/config/pet_params.yaml"
CONFIG_SAAS = "synthetic/config/saas_params.yaml"


@pytest.fixture(scope="module")
def pet_gen(tmp_path_factory):
    from synthetic.generators.pet_generator import PetGenerator
    out = tmp_path_factory.mktemp("pet_validate")
    gen = PetGenerator(CONFIG_PET, seed=42, mode="demo", n_customers=500)
    gen.generate(str(out))
    return out


@pytest.fixture(scope="module")
def saas_gen(tmp_path_factory):
    from synthetic.generators.saas_generator import SaasGenerator
    out = tmp_path_factory.mktemp("saas_validate")
    gen = SaasGenerator(CONFIG_SAAS, seed=42, mode="demo")
    gen.generate(str(out))
    return out


def test_pet_guest_checkout_rate(pet_gen):
    import pandas as pd
    df = pd.read_csv(pet_gen / "orders.csv")
    assert "customer_id" in df.columns
    null_rate = df["customer_id"].isna().mean()
    assert 0.23 <= null_rate <= 0.33, f"guest_checkout rate {null_rate:.3f} outside 23–33%"


def test_pet_utm_missing_rate(pet_gen):
    import pandas as pd
    df = pd.read_csv(pet_gen / "orders.csv")
    assert "channel_source" in df.columns
    null_rate = df["channel_source"].isna().mean()
    assert 0.17 <= null_rate <= 0.27, f"UTM missing rate {null_rate:.3f} outside 17–27%"


def test_pet_injected_issues_json_exists(pet_gen):
    qa_path = pet_gen.parent.parent / "qa" / "injected_issues.json"
    assert qa_path.exists(), "injected_issues.json not found"
    with open(qa_path) as f:
        report = json.load(f)
    assert "injected_issues" in report
    assert len(report["injected_issues"]) >= 3


def test_all_pet_issues_detected_by_validator(pet_gen):
    from synthetic.validators.validate_synthetic import validate
    result = validate("dp-pet-001", str(pet_gen))
    assert result["injected_issues_detected"] == result["injected_issues_total"], (
        f"Only {result['injected_issues_detected']}/{result['injected_issues_total']} issues detected"
    )


def test_saas_renewal_date_missing_rate(saas_gen):
    import pandas as pd
    df = pd.read_csv(saas_gen / "accounts.csv")
    assert "renewal_date" in df.columns
    null_rate = df["renewal_date"].isna().mean()
    assert 0.04 <= null_rate <= 0.10, f"renewal_date missing rate {null_rate:.3f} outside 4–10%"


def test_saas_usage_gap_present(saas_gen):
    import pandas as pd
    df = pd.read_csv(saas_gen / "product_usage.csv", parse_dates=["event_date"])
    dates = df["event_date"].dt.date.unique()
    dates_sorted = sorted(dates)
    max_gap = max(
        (dates_sorted[i + 1] - dates_sorted[i]).days
        for i in range(len(dates_sorted) - 1)
    )
    assert max_gap >= 14, f"Expected usage gap ≥14 days, found max gap {max_gap} days"


def test_saas_injected_issues_json_exists(saas_gen):
    qa_path = saas_gen.parent.parent / "qa" / "injected_issues.json"
    assert qa_path.exists()
    with open(qa_path) as f:
        report = json.load(f)
    assert len(report["injected_issues"]) >= 3
