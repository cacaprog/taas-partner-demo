"""Gate 2 — Feature Quality tests."""

import json
import pandas as pd
import numpy as np
import pytest


@pytest.fixture
def valid_features():
    rng = np.random.default_rng(42)
    n = 500
    return pd.DataFrame({
        "recency_days": rng.normal(50, 20, n),
        "frequency": rng.poisson(5, n).astype(float),
        "monetary": rng.lognormal(5, 0.5, n),
        "engagement_score": rng.beta(2, 5, n),
        "churn_label": (rng.random(n) < 0.20).astype(int),
    })


def test_missing_rate_passes_below_threshold(valid_features):
    from shared.validators.gate2 import check_missing_rate
    result = check_missing_rate(valid_features)
    assert result["passed"] is True


def test_missing_rate_alerts_above_threshold():
    from shared.validators.gate2 import check_missing_rate
    df = pd.DataFrame({
        "feature_a": [None] * 250 + [1.0] * 250,  # 50% missing
        "churn_label": [0] * 500,
    })
    result = check_missing_rate(df)
    assert result["passed"] is False


def test_leakage_check_passes_no_correlation(valid_features):
    from shared.validators.gate2 import check_leakage
    result = check_leakage(valid_features, "churn_label")
    assert result["passed"] is True


def test_leakage_check_blocks_perfect_correlation():
    from shared.validators.gate2 import check_leakage
    rng = np.random.default_rng(42)
    labels = (rng.random(500) < 0.2).astype(int)
    df = pd.DataFrame({
        "leaky_feature": labels.astype(float),  # correlation = 1.0 with target
        "normal_feature": rng.normal(0, 1, 500),
        "churn_label": labels,
    })
    result = check_leakage(df, "churn_label")
    assert result["passed"] is False
    assert result.get("blocking") is True


def test_psi_passes_similar_distributions(valid_features):
    from shared.validators.gate2 import check_psi
    result = check_psi(valid_features, valid_features)  # identical → PSI = 0
    assert result["passed"] is True


def test_churn_volume_passes_sufficient_events(valid_features):
    from shared.validators.gate2 import check_churn_volume
    result = check_churn_volume(valid_features, "churn_label")
    assert result["passed"] is True


def test_churn_volume_alerts_few_events():
    from shared.validators.gate2 import check_churn_volume
    df = pd.DataFrame({"churn_label": [0] * 490 + [1] * 10})  # only 10 churn events
    result = check_churn_volume(df, "churn_label")
    assert result["passed"] is False
