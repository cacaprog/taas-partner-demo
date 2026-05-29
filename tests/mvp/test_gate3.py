"""Gate 3 — Model Performance tests."""

import json
import pytest


def test_auc_roc_passes_above_threshold():
    from shared.validators.gate3 import check_auc_roc
    result = check_auc_roc(0.75, threshold=0.70)
    assert result["passed"] is True
    assert result.get("blocking") is not True


def test_auc_roc_blocks_below_threshold():
    from shared.validators.gate3 import check_auc_roc
    result = check_auc_roc(0.65, threshold=0.70)
    assert result["passed"] is False
    assert result["blocking"] is True


def test_precision_top20_alerts_below_threshold():
    from shared.validators.gate3 import check_precision_top20
    result = check_precision_top20(0.48, threshold=0.55)
    assert result["passed"] is False
    assert result.get("blocking") is not True  # alert only, not blocking


def test_ks_statistic_alerts_below_threshold():
    from shared.validators.gate3 import check_ks_statistic
    result = check_ks_statistic(0.20, threshold=0.25)
    assert result["passed"] is False


def test_lift_decile1_alerts_below_threshold():
    from shared.validators.gate3 import check_lift_decile1
    result = check_lift_decile1(1.5, threshold=2.0)
    assert result["passed"] is False
    assert result.get("blocking") is not True


def test_run_gate3_passes_with_good_metrics(tmp_path):
    from shared.validators.gate3 import run_gate3
    import json
    metrics_path = tmp_path / "metrics.json"
    metrics_path.write_text(json.dumps({
        "auc_roc": 0.76,
        "precision_top20": 0.60,
        "ks_statistic": 0.30,
        "brier_score": 0.15,
        "lift_decile1": 2.5,
    }))
    # Need to create the qa dir
    qa_dir = tmp_path / "qa"
    qa_dir.mkdir()
    result = run_gate3("dp-pet-001", "RETEN-001", str(metrics_path), qa_dir=str(qa_dir))
    assert result["status"] in ("PASSED", "PASSED_WITH_WARNINGS")


def test_run_gate3_blocks_with_low_auc(tmp_path):
    from shared.validators.gate3 import run_gate3
    import json
    metrics_path = tmp_path / "metrics.json"
    metrics_path.write_text(json.dumps({"auc_roc": 0.62}))
    qa_dir = tmp_path / "qa"
    qa_dir.mkdir()
    result = run_gate3("dp-pet-001", "RETEN-001", str(metrics_path), qa_dir=str(qa_dir))
    assert result["status"] == "BLOCKED"
