"""Tests for aquis001_executive_report gate-blocked behavior."""
import json
from pathlib import Path

import pandas as pd
import pytest

from shared.generators.builders.aquis001_executive_report import build
from shared.generators.builders.aquis001_models import EngagementConfig
from shared.generators.builders.aquis001_vertical_config import get_config


def _make_case(tmp_path: Path, auc: float, n_leads: int = 100):
    case_root = tmp_path / "cases" / "dp-test"
    qa_dir = case_root / "qa"
    out_dir = case_root / "outputs" / "aquis001"
    qa_dir.mkdir(parents=True)
    out_dir.mkdir(parents=True)

    metrics = {
        "auc_roc": auc,
        "ks_statistic": 0.30,
        "brier_score": 0.12,
        "precision_top20": 0.65,
        "lift_decile1": 2.5,
    }
    (qa_dir / "aquis001_metrics.json").write_text(json.dumps(metrics), encoding="utf-8")

    leads = [{"lead_id": f"l{i}", "lead_score": 0.8, "priority_tier": "hot"} for i in range(5)]
    leads += [{"lead_id": f"l{i}", "lead_score": 0.1, "priority_tier": "suppress"} for i in range(5, n_leads)]
    pd.DataFrame(leads).to_csv(out_dir / "01_score_file.csv", index=False)

    return case_root, out_dir


def _make_config():
    return EngagementConfig(
        case_id="dp-test",
        icp="saas",
        client_label="Cliente Teste",
        analyst="Conectivo",
        engagement_date="2026-06-02",
    )


def test_blocked_gate_suppresses_mrr_projection(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    case_root, out_dir = _make_case(tmp_path, auc=0.51)
    vconfig = get_config("saas")
    config = _make_config()

    md_path, _, gate_pass = build(config, vconfig, case_root, out_dir)

    assert gate_pass is False
    content = md_path.read_text(encoding="utf-8")
    assert "MRR adicional estimado" not in content
    assert "BLOQUEADO" in content
    assert "Protocolo 9.1" in content


def test_approved_gate_includes_mrr_projection(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    case_root, out_dir = _make_case(tmp_path, auc=0.80)
    vconfig = get_config("saas")
    config = _make_config()

    md_path, _, gate_pass = build(config, vconfig, case_root, out_dir)

    assert gate_pass is True
    content = md_path.read_text(encoding="utf-8")
    assert "MRR adicional estimado" in content
