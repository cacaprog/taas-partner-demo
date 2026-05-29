"""Tests for DashboardGenerator using existing case fixture data."""
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT))

from shared.generators.dashboard_generator import DashboardGenerator
from shared.generators.errors import GateDependencyError, InputValidationError, OutputValidationError
from shared.generators.validator import DashboardValidator
from shared.generators.readers.cases_reader import get_contracted_tasks


# ── validate_inputs ───────────────────────────────────────────────────────

def test_validate_inputs_passes_when_gate4_exists():
    gen = DashboardGenerator(case_id="dp-pet-001")
    gen.validate_inputs()  # should not raise


def test_validate_inputs_raises_when_gate4_missing(tmp_path):
    gen = DashboardGenerator(case_id="dp-pet-001", output_dir=str(tmp_path))
    # Override _cases_root to point at an empty dir
    gen._cases_root = tmp_path
    (tmp_path / "dp-pet-001" / "qa").mkdir(parents=True)
    with pytest.raises(InputValidationError) as exc_info:
        gen.validate_inputs()
    assert "gate4_report" in str(exc_info.value)


# ── check_gate_status ─────────────────────────────────────────────────────

def test_check_gate_status_passes_for_pet():
    gen = DashboardGenerator(case_id="dp-pet-001")
    gen.check_gate_status()  # gate4 status is PASSED


def test_check_gate_status_raises_for_failed_gate(tmp_path):
    import json
    gen = DashboardGenerator(case_id="dp-pet-001")
    gen._cases_root = tmp_path
    qa_dir = tmp_path / "dp-pet-001" / "qa"
    qa_dir.mkdir(parents=True)
    (qa_dir / "gate4_report.json").write_text(json.dumps({"status": "FAILED"}))
    with pytest.raises(GateDependencyError):
        gen.check_gate_status()


# ── contracted_tasks ──────────────────────────────────────────────────────

def test_contracted_tasks_pet():
    tasks = get_contracted_tasks("dp-pet-001")
    assert "DIAG-001" in tasks
    assert "RETEN-001" in tasks
    assert "AQUIS-002" in tasks
    assert "EXPAN-001" not in tasks


def test_contracted_tasks_moda():
    tasks = get_contracted_tasks("dp-moda-001")
    assert "DIAG-001" in tasks
    assert "RETEN-001" in tasks
    assert "EXPAN-001" in tasks
    assert "AQUIS-002" not in tasks


def test_contracted_tasks_saas():
    tasks = get_contracted_tasks("dp-saas-001")
    assert "DIAG-001" in tasks
    assert "AQUIS-001" in tasks
    assert "RETEN-001" in tasks


# ── build_context ─────────────────────────────────────────────────────────

def test_build_context_returns_correct_case_id():
    gen = DashboardGenerator(case_id="dp-pet-001")
    ctx = gen.build_context()
    assert ctx["case"]["case_id"] == "dp-pet-001"


def test_build_context_task_sections_match_contracted_tasks():
    gen = DashboardGenerator(case_id="dp-pet-001")
    ctx = gen.build_context()
    task_ids = [t["task_id"] for t in ctx["tasks"]]
    contracted = get_contracted_tasks("dp-pet-001")
    assert set(task_ids) == set(contracted)


def test_build_context_timeline_not_empty():
    gen = DashboardGenerator(case_id="dp-pet-001")
    ctx = gen.build_context()
    assert len(ctx["timeline"]) > 0


# ── render + DashboardValidator ───────────────────────────────────────────

def test_render_produces_valid_html_pet():
    gen = DashboardGenerator(case_id="dp-pet-001")
    ctx = gen.build_context()
    html = gen.render(ctx)
    contracted = get_contracted_tasks("dp-pet-001")
    validator = DashboardValidator()
    violations = validator.validate(html, "dp-pet-001", contracted)
    assert violations == [], f"Violations: {violations}"


def test_render_produces_valid_html_moda():
    gen = DashboardGenerator(case_id="dp-moda-001")
    ctx = gen.build_context()
    html = gen.render(ctx)
    contracted = get_contracted_tasks("dp-moda-001")
    validator = DashboardValidator()
    violations = validator.validate(html, "dp-moda-001", contracted)
    assert violations == [], f"Violations: {violations}"


def test_render_produces_valid_html_saas():
    gen = DashboardGenerator(case_id="dp-saas-001")
    ctx = gen.build_context()
    html = gen.render(ctx)
    contracted = get_contracted_tasks("dp-saas-001")
    validator = DashboardValidator()
    violations = validator.validate(html, "dp-saas-001", contracted)
    assert violations == [], f"Violations: {violations}"


# ── file size ─────────────────────────────────────────────────────────────

def test_all_dashboards_under_5mb():
    for case_id in ("dp-pet-001", "dp-moda-001", "dp-saas-001"):
        gen = DashboardGenerator(case_id=case_id)
        ctx = gen.build_context()
        html = gen.render(ctx)
        size = len(html.encode("utf-8"))
        assert size < 5 * 1024 * 1024, f"{case_id} dashboard is {size / 1024 / 1024:.1f}MB (limit: 5MB)"


# ── write ─────────────────────────────────────────────────────────────────

def test_write_creates_file(tmp_path):
    gen = DashboardGenerator(case_id="dp-pet-001", output_dir=str(tmp_path))
    ctx = gen.build_context()
    html = gen.render(ctx)
    out_path = gen.write(html)
    assert out_path.exists()
    assert out_path.name == "dashboard_client.html"
    assert out_path.stat().st_size > 0


# ── T120: new entity tests ────────────────────────────────────────────────

def test_read_churn_history_returns_trend_points_or_empty():
    """read_churn_history returns list[TrendPoint] or [] if file absent."""
    from shared.generators.readers.parquet_reader import read_churn_history
    result = read_churn_history("dp-pet-001")
    # Either a list of TrendPoints or an empty list — never raises
    assert isinstance(result, list)
    for tp in result:
        assert "period_label" in tp
        assert "value" in tp
        assert isinstance(tp["value"], float)


def test_build_freshness_attention_status():
    """build_freshness returns 'attention' when last_run is 8 days ago."""
    from shared.generators.builders.freshness_builder import build_freshness
    from shared.generators.models import DataFreshnessMetadata
    today = date.today()
    meta = DataFreshnessMetadata(
        last_run=(today - timedelta(days=8)).isoformat(),
        next_scheduled_run="",
        model_versions={},
        data_sources=[],
        score_coverage=1.0,
        records_scored=0,
        warnings=[],
    )
    result = build_freshness(meta, today=today)
    assert result["status"] == "attention"
    assert result["status_label"] == "Atenção"


def test_build_freshness_updated_status():
    """build_freshness returns 'updated' when last_run is 3 days ago."""
    from shared.generators.builders.freshness_builder import build_freshness
    from shared.generators.models import DataFreshnessMetadata
    today = date.today()
    meta = DataFreshnessMetadata(
        last_run=(today - timedelta(days=3)).isoformat(),
        next_scheduled_run="",
        model_versions={},
        data_sources=[],
        score_coverage=1.0,
        records_scored=0,
        warnings=[],
    )
    result = build_freshness(meta, today=today)
    assert result["status"] == "updated"


def test_build_freshness_stale_status():
    """build_freshness returns 'stale' when last_run is 20 days ago."""
    from shared.generators.builders.freshness_builder import build_freshness
    from shared.generators.models import DataFreshnessMetadata
    today = date.today()
    meta = DataFreshnessMetadata(
        last_run=(today - timedelta(days=20)).isoformat(),
        next_scheduled_run="",
        model_versions={},
        data_sources=[],
        score_coverage=1.0,
        records_scored=0,
        warnings=[],
    )
    result = build_freshness(meta, today=today)
    assert result["status"] == "stale"


def test_score_data_json_valid_in_rendered_html():
    """When RETEN-001 is ready, <script id='score-data'> contains valid JSON."""
    gen = DashboardGenerator(case_id="dp-pet-001")
    ctx = gen.build_context()
    html = gen.render(ctx)
    # Find the score-data script tag
    marker = '<script id="score-data" type="application/json">'
    if marker not in html:
        pytest.skip("score-data not present (RETEN-001 not ready)")
    start = html.index(marker) + len(marker)
    end = html.index("</script>", start)
    payload = html[start:end].strip()
    parsed = json.loads(payload)
    assert isinstance(parsed, list)
    if parsed:
        assert "customer_id" in parsed[0]
        assert "score" in parsed[0]
        assert "tier" in parsed[0]


def test_read_score_records_returns_list():
    """read_score_records returns list[ScoreRecord] or [] — never raises."""
    from shared.generators.readers.qa_readers import read_score_records
    result = read_score_records("dp-pet-001")
    assert isinstance(result, list)
    for r in result:
        assert "customer_id" in r
        assert "score" in r
        assert r["tier"] in ("critical", "high", "medium", "low")


def test_read_winback_segments_returns_list():
    """read_winback_segments returns list[WinBackSegment] or [] — never raises."""
    from shared.generators.readers.winback_reader import read_winback_segments
    result = read_winback_segments("dp-pet-001")
    assert isinstance(result, list)
    for seg in result:
        assert "segment_name" in seg
        assert "customer_count" in seg


def test_overview_builder_returns_cards():
    """build_overview returns kpi_cards and task_summary_cards."""
    from shared.generators.builders.overview_builder import build_overview
    from shared.generators.builders.task_builder import TaskSectionBuilder
    from shared.generators.readers.cases_reader import get_contracted_tasks
    tasks = TaskSectionBuilder("dp-pet-001", get_contracted_tasks("dp-pet-001")).build()
    result = build_overview(tasks)
    assert "kpi_cards" in result
    assert "task_summary_cards" in result
    assert isinstance(result["task_summary_cards"], list)
    assert len(result["task_summary_cards"]) == len(tasks)
