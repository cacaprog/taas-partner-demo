"""Tests for aquis001_feature_analysis builder."""
from pathlib import Path

from shared.generators.builders.aquis001_feature_analysis import _build_mql_gap
from shared.generators.builders.aquis001_vertical_config import get_config


def _vconfig():
    return get_config("saas")


def test_mql_gap_guard_rejects_template_placeholders(tmp_path):
    """When input-contract.md contains raw template placeholders, _build_mql_gap
    must not include them in the output — it should fall back to the generic message."""
    spec_dir = tmp_path / "spec"
    spec_dir.mkdir()
    contract = spec_dir / "input-contract.md"
    contract.write_text(
        "# Learning Record — {CASE_ID} / {TASK_ID}\n**Data:** {DATE}\n",
        encoding="utf-8",
    )

    result = _build_mql_gap(tmp_path, _vconfig(), ["lead_source", "demo_requested"])

    assert "{CASE_ID}" not in result
    assert "{DATE}" not in result
    assert "Learning Record" not in result


def test_mql_gap_renders_real_contract(tmp_path):
    """When input-contract.md contains real criteria, they appear in the output."""
    spec_dir = tmp_path / "spec"
    spec_dir.mkdir()
    contract = spec_dir / "input-contract.md"
    contract.write_text(
        "## Definição de MQL Atual\nCargo é CMO ou VP Sales\n",
        encoding="utf-8",
    )

    result = _build_mql_gap(tmp_path, _vconfig(), ["lead_source"])

    assert "CMO" in result or "VP Sales" in result


def test_mql_gap_fallback_when_no_contract(tmp_path):
    """When no input-contract.md exists, returns the generic model-based recommendation."""
    result = _build_mql_gap(tmp_path, _vconfig(), ["lead_source", "demo_requested"])

    assert "modelo identificou" in result.lower() or "preditores" in result.lower()
    assert "{CASE_ID}" not in result
