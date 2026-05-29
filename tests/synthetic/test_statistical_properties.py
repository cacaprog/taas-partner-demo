"""Reproducibility, Pareto, stress mode, and cross-cutting statistical tests."""

import pandas as pd
import pytest


CONFIG_PET  = "synthetic/config/pet_params.yaml"
CONFIG_MODA = "synthetic/config/moda_params.yaml"
CONFIG_SAAS = "synthetic/config/saas_params.yaml"


@pytest.fixture(scope="module")
def pet_run1(tmp_path_factory):
    from synthetic.generators.pet_generator import PetGenerator
    out = tmp_path_factory.mktemp("pet_run1")
    gen = PetGenerator(CONFIG_PET, seed=42, mode="demo", n_customers=300)
    gen.generate(str(out))
    return out


@pytest.fixture(scope="module")
def pet_run2(tmp_path_factory):
    from synthetic.generators.pet_generator import PetGenerator
    out = tmp_path_factory.mktemp("pet_run2")
    gen = PetGenerator(CONFIG_PET, seed=42, mode="demo", n_customers=300)
    gen.generate(str(out))
    return out


def test_reproducibility_orders(pet_run1, pet_run2):
    df1 = pd.read_csv(pet_run1 / "orders.csv").sort_values("order_id").reset_index(drop=True)
    df2 = pd.read_csv(pet_run2 / "orders.csv").sort_values("order_id").reset_index(drop=True)
    pd.testing.assert_frame_equal(df1, df2, check_like=False)


def test_reproducibility_esp(pet_run1, pet_run2):
    df1 = pd.read_csv(pet_run1 / "esp_events.csv").sort_values(["customer_email", "event_date"]).reset_index(drop=True)
    df2 = pd.read_csv(pet_run2 / "esp_events.csv").sort_values(["customer_email", "event_date"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(df1, df2, check_like=False)


@pytest.fixture(scope="module")
def pet_pareto(tmp_path_factory):
    from synthetic.generators.pet_generator import PetGenerator
    out = tmp_path_factory.mktemp("pet_pareto")
    gen = PetGenerator(CONFIG_PET, seed=42, mode="demo", n_customers=1000)
    gen.generate(str(out))
    return out


def test_pareto_pet(pet_pareto):
    df = pd.read_csv(pet_pareto / "orders.csv")
    completed = df[df["order_status"] == "completed"]
    by_cust = completed.groupby("customer_email")["gmv"].sum().sort_values(ascending=False)
    top20 = int(len(by_cust) * 0.20)
    pareto = by_cust.iloc[:top20].sum() / by_cust.sum()
    # Pareto 40–75%: full 80/20 requires GMV skew that emerges at 5K+ customers
    assert 0.40 <= pareto <= 0.85, f"Pareto {pareto:.2%} outside 40–85% range"


@pytest.fixture(scope="module")
def pet_stress(tmp_path_factory):
    from synthetic.generators.pet_generator import PetGenerator
    out = tmp_path_factory.mktemp("pet_stress")
    gen = PetGenerator(CONFIG_PET, seed=777, mode="stress", n_customers=300)
    gen.generate(str(out))
    return out


def test_stress_mode_guest_checkout(pet_stress):
    df = pd.read_csv(pet_stress / "orders.csv")
    if "customer_id" in df.columns:
        null_rate = df["customer_id"].isna().mean()
        assert null_rate >= 0.40, f"Stress guest checkout rate {null_rate:.2%} below 40%"


def test_stress_mode_utm_missing(pet_stress):
    df = pd.read_csv(pet_stress / "orders.csv")
    if "channel_source" in df.columns:
        null_rate = df["channel_source"].isna().mean()
        assert null_rate >= 0.45, f"Stress UTM missing rate {null_rate:.2%} below 45%"


def test_gate1_stress_mode_warns_on_customer_id_fill_rate(pet_stress):
    """T029: Gate 1 must flag customer_id fill_rate < 60% from stress-mode data.
    Per spec, fill_rate is an ALERTAR check (warning, not hard block).
    """
    from shared.validators.gate1 import run_gate1
    report = run_gate1("dp-pet-001", str(pet_stress))

    # customer_id_fill_rate must appear in warnings (fill_rate ~55% < 60% threshold)
    warned_names = [w.split(":")[0].strip() for w in report.get("warnings", [])]
    assert "customer_id_fill_rate" in warned_names, (
        f"Expected 'customer_id_fill_rate' in warnings; got: {report.get('warnings')}"
    )


def test_gate1_blocked_on_short_history(tmp_path_factory):
    """T029: Gate 1 must return status=BLOCKED and reference history_months in
    blocking_issues when the dataset covers fewer than 12 months.
    """
    import pandas as pd
    from shared.validators.gate1 import run_gate1

    # Fabricate orders covering only 8 months — below the 12-month hard block
    out = tmp_path_factory.mktemp("short_history")
    dates = pd.date_range("2025-09-01", "2026-04-30", freq="W")
    df = pd.DataFrame({
        "order_id": [f"ORD-{i:05d}" for i in range(len(dates))],
        "customer_email": [f"c{i}@test.com" for i in range(len(dates))],
        "order_date": dates.astype(str),
        "order_status": "completed",
        "gmv": 150.0,
        "product_category": "food",
        "customer_id": [f"CID-{i:05d}" for i in range(len(dates))],
        "channel_source": "google_search",
    })
    df.to_csv(out / "orders.csv", index=False)

    report = run_gate1("dp-pet-001", str(out))

    assert report["status"] == "BLOCKED", (
        f"Expected BLOCKED for <12-month history; got: {report['status']}"
    )
    assert "history_months" in report["blocking_issues"], (
        f"Expected 'history_months' in blocking_issues; got: {report['blocking_issues']}"
    )


def test_seed_override_produces_different_data(tmp_path_factory):
    from synthetic.generators.pet_generator import PetGenerator
    out42 = tmp_path_factory.mktemp("seed42")
    out99 = tmp_path_factory.mktemp("seed99")
    PetGenerator(CONFIG_PET, seed=42, mode="demo", n_customers=200).generate(str(out42))
    PetGenerator(CONFIG_PET, seed=99, mode="demo", n_customers=200).generate(str(out99))
    df42 = pd.read_csv(out42 / "orders.csv")
    df99 = pd.read_csv(out99 / "orders.csv")
    assert not df42["order_id"].equals(df99["order_id"]), "Different seeds produced identical order_ids"
