"""Unit tests for diag001_roadmap PPTX generation and topological sort."""

import pytest

from shared.generators.builders.diag001_models import (
    DataGap,
    EngagementConfig,
    RoadmapResult,
    ViabilityEntry,
)
from shared.generators.builders.diag001_roadmap import _topological_sort, build_pptx


def _make_gap(gap_id: str, rank: int, deps: list[str] | None = None) -> DataGap:
    return DataGap(
        gap_id=gap_id,
        priority_rank=rank,
        root_cause=f"Causa raiz do {gap_id}",
        internal_option="Remediação interna",
        external_option="Remediação via Conectivo",
        effort_estimate="15 dias",
        upstream_deps=deps or [],
        downstream_tasks=["RETEN-001"],
    )


def _make_roadmap(gaps: list[DataGap]) -> RoadmapResult:
    return RoadmapResult(
        case_id="dp-test-001",
        gaps=gaps,
        recommended_next_task=ViabilityEntry(
            task_id="RETEN-001",
            task_name="Churn Prediction",
            status="yellow",
            unmet_preconditions=[],
            remediation_effort="2 semanas",
        ),
        engagement_composite=72.0,
        overall_viability="yellow",
        client_label="Cliente Teste",
        declared_objective="Reduzir churn",
    )


def test_topological_sort_no_deps():
    gaps = [_make_gap("GAP-001", 1), _make_gap("GAP-002", 2)]
    sorted_gaps = _topological_sort(gaps)
    assert len(sorted_gaps) == 2
    assert sorted_gaps[0].roadmap_day >= 1


def test_topological_sort_dependency_ordering():
    g1 = _make_gap("GAP-001", 1)
    g2 = _make_gap("GAP-002", 2, deps=["GAP-001"])
    sorted_gaps = _topological_sort([g1, g2])
    gap_days = {g.gap_id: g.roadmap_day for g in sorted_gaps}
    assert gap_days["GAP-002"] > gap_days["GAP-001"], (
        "GAP-002 (dependent) must start after GAP-001"
    )


def test_topological_sort_circular_dep_raises():
    g1 = _make_gap("GAP-001", 1, deps=["GAP-002"])
    g2 = _make_gap("GAP-002", 2, deps=["GAP-001"])
    with pytest.raises(ValueError, match="Circular dependency"):
        _topological_sort([g1, g2])


def test_pptx_has_exactly_5_slides(tmp_path):
    pptx_path = tmp_path / "04_roadmap.pptx"
    gaps = [_make_gap("GAP-001", 1), _make_gap("GAP-002", 2)]
    roadmap = _make_roadmap(gaps)
    build_pptx(roadmap, pptx_path)
    assert pptx_path.exists()
    from pptx import Presentation
    prs = Presentation(str(pptx_path))
    assert len(prs.slides) == 5


def test_pptx_slide_titles(tmp_path):
    pptx_path = tmp_path / "04_roadmap.pptx"
    roadmap = _make_roadmap([_make_gap("GAP-001", 1)])
    build_pptx(roadmap, pptx_path)
    from pptx import Presentation
    prs = Presentation(str(pptx_path))
    expected_title_fragments = [
        "Resumo Executivo",
        "Lista de Gaps",
        "Opções de Remediação",
        "Roadmap de 90 Dias",
        "Próxima Task",
    ]
    for slide, fragment in zip(prs.slides, expected_title_fragments):
        all_text = " ".join(
            shape.text for shape in slide.shapes if shape.has_text_frame
        )
        assert fragment in all_text, f"Expected '{fragment}' in slide text. Got: {all_text[:100]}"


def test_pptx_no_gaps_still_5_slides(tmp_path):
    pptx_path = tmp_path / "04_roadmap_empty.pptx"
    roadmap = RoadmapResult(
        case_id="dp-test-001",
        gaps=[],
        recommended_next_task=None,
        engagement_composite=90.0,
        overall_viability="green",
        client_label="Cliente X",
        declared_objective="Crescer",
    )
    build_pptx(roadmap, pptx_path)
    from pptx import Presentation
    prs = Presentation(str(pptx_path))
    assert len(prs.slides) == 5
