"""Tests for the theme selector (spec 004): dual palette embedding + toggle JS."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT))

from shared.generators.dashboard_generator import DashboardGenerator
from shared.generators.validator import DashboardValidator
from shared.generators.theme_palette import DARK_PALETTE, LIGHT_PALETTE
from shared.generators.builders.charts import reten_charts, aquis001_charts, aquis002_charts, expan001_charts, diag_charts


CASE_ID = "dp-pet-001"


# ── Theme palette constants ───────────────────────────────────────────────────

def test_dark_palette_risk_tiers_length():
    assert len(DARK_PALETTE["risk_tiers"]) == 4


def test_light_palette_risk_tiers_length():
    assert len(LIGHT_PALETTE["risk_tiers"]) == 4


def test_dark_palette_channel_series_length():
    assert len(DARK_PALETTE["channel_series"]) >= 4


def test_light_palette_channel_series_length():
    assert len(LIGHT_PALETTE["channel_series"]) >= 4


def test_palettes_have_all_required_fields():
    required = [
        "risk_tiers", "channel_series", "trend_primary", "trend_secondary",
        "reference_line", "grid_color", "tick_color", "tooltip_bg", "tooltip_text",
    ]
    for field in required:
        assert field in DARK_PALETTE, f"DARK_PALETTE missing {field}"
        assert field in LIGHT_PALETTE, f"LIGHT_PALETTE missing {field}"


# ── Chart builder dual palette output ────────────────────────────────────────

def _assert_chart_palette_parity(charts):
    for chart in charts:
        assert "dark_colors" in chart, f"Chart {chart.get('chart_id')} missing dark_colors"
        assert "light_colors" in chart, f"Chart {chart.get('chart_id')} missing light_colors"
        assert len(chart["dark_colors"]) == len(chart["light_colors"]), (
            f"Chart {chart['chart_id']} palette parity violation: "
            f"dark={len(chart['dark_colors'])} light={len(chart['light_colors'])}"
        )
        assert len(chart["dark_colors"]) > 0, f"Chart {chart['chart_id']} has empty dark_colors"


def test_reten_charts_dual_palette():
    charts = reten_charts.build(CASE_ID)
    assert len(charts) > 0, "reten_charts.build() returned no charts"
    _assert_chart_palette_parity(charts)


def test_aquis001_charts_dual_palette():
    charts = aquis001_charts.build(CASE_ID)
    if charts:
        _assert_chart_palette_parity(charts)


def test_aquis002_charts_dual_palette():
    charts = aquis002_charts.build(CASE_ID)
    if charts:
        _assert_chart_palette_parity(charts)


def test_diag_charts_dual_palette():
    charts = diag_charts.build(CASE_ID)
    if charts:
        _assert_chart_palette_parity(charts)


# ── Generated HTML validator checks ──────────────────────────────────────────

@pytest.fixture(scope="module")
def generated_html():
    gen = DashboardGenerator(case_id=CASE_ID)
    ctx = gen.build_context()
    return gen.render(ctx)


def test_validator_all_theme_checks_pass(generated_html):
    from shared.generators.readers.cases_reader import get_contracted_tasks
    contracted = get_contracted_tasks(CASE_ID)
    validator = DashboardValidator()
    violations = validator.validate(generated_html, CASE_ID, contracted)
    theme_violations = [v for v in violations if any(kw in v for kw in [
        "data-theme", "theme-toggle", "dark-colors", "light-colors",
        "dashCharts", "CASE_ID", "palette parity",
    ])]
    assert theme_violations == [], f"Theme validator violations: {theme_violations}"


def test_light_token_block_present(generated_html):
    assert ':root[data-theme="light"]' in generated_html


def test_toggle_button_present(generated_html):
    assert '<button id="theme-toggle"' in generated_html


def test_chart_registry_init_present(generated_html):
    assert "window.dashCharts = {}" in generated_html


def test_case_id_defined_before_theme_init(generated_html):
    assert "const CASE_ID =" in generated_html


def test_canvas_count_matches_chart_count(generated_html):
    import re
    canvas_count = len(re.findall(r'<canvas\s', generated_html))
    chart_init_count = len(re.findall(r'new Chart\(', generated_html))
    assert canvas_count == chart_init_count, (
        f"Canvas count ({canvas_count}) != Chart init count ({chart_init_count})"
    )


def test_all_canvases_have_dual_palette_attrs(generated_html):
    import re
    canvas_pattern = re.compile(r'<canvas\s[^>]*>', re.DOTALL)
    for m in canvas_pattern.finditer(generated_html):
        tag = m.group(0)
        canvas_id = re.search(r'id="([^"]+)"', tag)
        cid = canvas_id.group(1) if canvas_id else "(unknown)"
        assert 'data-dark-colors=' in tag, f"Canvas #{cid} missing data-dark-colors"
        assert 'data-light-colors=' in tag, f"Canvas #{cid} missing data-light-colors"
