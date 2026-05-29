from __future__ import annotations
from typing import Literal, TypedDict


class InsightMetric(TypedDict):
    label: str
    value: str
    unit: str | None
    emphasis: Literal["neutral", "positive", "warning", "danger"]


class ImportGuide(TypedDict):
    esp_name: str
    steps: list[str]


class ModelCardSummary(TypedDict):
    algorithm: str
    key_features: list[str]
    auc_roc: float
    performance_tier: str
    score_date: str
    valid_until: str
    model_version: str


class EmbeddedChart(TypedDict):
    chart_id: str
    title: str
    html_div: str
    caption: str | None


class Deliverable(TypedDict):
    name: str
    format: str
    status: Literal["available", "pending", "blocked"]
    download_type: Literal["base64_csv", "file_link", "embedded_view", "none"]
    download_payload: str | None
    filename: str | None
    import_guide: ImportGuide | None
    model_card_summary: ModelCardSummary | None


class TaskSection(TypedDict):
    task_id: str
    label: str
    status: Literal["ready", "in_progress", "pending", "blocked"]
    status_note: str | None
    insights: list[InsightMetric]
    deliverables: list[Deliverable]
    charts: list[EmbeddedChart]


class CaseSummary(TypedDict):
    case_id: str
    vertical: str
    status: str
    contracted_tasks: list[str]
    project_start: str
    primary_contact: str


class TimelineEvent(TypedDict):
    phase: str
    planned_date: str
    actual_date: str | None
    status: Literal["completed", "in_progress", "upcoming", "overdue"]
    note: str | None


class DashboardContext(TypedDict):
    case: CaseSummary
    tasks: list[TaskSection]
    timeline: list[TimelineEvent]
    generated_at: str
