"""Shared dataclasses for DIAG-001 deliverables pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Literal


@dataclass
class FieldInfo:
    field_name: str
    data_type: str
    fill_rate: float
    is_critical: bool
    pii_flag: bool = False


@dataclass
class DataSource:
    source_name: str
    system_type: str
    data_format: str
    estimated_rows: int
    update_frequency: str
    history_months: float
    fields: list[FieldInfo] = field(default_factory=list)
    overlaps_with: list[str] = field(default_factory=list)
    gaps: list[str] = field(default_factory=list)


@dataclass
class EngagementConfig:
    case_id: str
    vertical: str
    client_label: str
    declared_objective: str
    analyst: str
    engagement_date: str
    dimension_weights: dict[str, float] = field(default_factory=lambda: {
        "completude": 0.20,
        "consistencia": 0.20,
        "temporalidade": 0.20,
        "granularidade": 0.20,
        "lgpd_conformidade": 0.20,
    })
    dpa_confirmed: bool = False


@dataclass
class QualityDimension:
    source_name: str
    dimension: Literal["completude", "consistencia", "temporalidade", "granularidade", "lgpd_conformidade"]
    score: float
    weight: float
    justification: str


@dataclass
class PiiDetection:
    pattern_type: str
    location: str
    sample: str


@dataclass
class PiiCheckReport:
    passed: bool
    detections: list[PiiDetection]
    dpa_confirmed: bool
    checked_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ViabilityEntry:
    task_id: str
    task_name: str
    status: Literal["green", "yellow", "red"]
    unmet_preconditions: list[str]
    remediation_effort: str
    blocking_signals: list[str] = field(default_factory=list)


@dataclass
class DataGap:
    gap_id: str
    priority_rank: int
    root_cause: str
    internal_option: str
    external_option: str
    effort_estimate: str
    upstream_deps: list[str] = field(default_factory=list)
    downstream_tasks: list[str] = field(default_factory=list)
    roadmap_day: int = 1


@dataclass
class HandoffSession:
    case_id: str
    scheduled_datetime: str
    decisor_confirmed: bool
    recording_deadline: str
    recording_link: str | None = None
    recording_overdue: bool = False


@dataclass
class ScorecardSourceResult:
    source_name: str
    dimensions: dict[str, QualityDimension]
    composite_score: float
    status: Literal["ok", "warning", "blocked"]


@dataclass
class ScorecardResult:
    case_id: str
    engagement: EngagementConfig
    sources: list[ScorecardSourceResult]
    engagement_composite: float
    generated_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ViabilityResult:
    case_id: str
    vertical: str
    declared_objective: str
    tasks: list[ViabilityEntry]
    has_consultoria_recommendation: bool
    generated_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class RoadmapResult:
    case_id: str
    gaps: list[DataGap]
    recommended_next_task: ViabilityEntry | None
    engagement_composite: float
    overall_viability: str
    client_label: str
    declared_objective: str
    generated_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class DeliverableManifest:
    case_id: str
    generated_at: str
    deliverable_01_pdf: Path | None
    deliverable_02_pdf: Path | None
    deliverable_02_xlsx: Path | None
    deliverable_04_pptx: Path | None
    deliverable_05_brief_pdf: Path | None
    master_pdf: Path | None
    pii_check_passed: bool
    gate1_status: str
