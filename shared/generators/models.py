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
    config: dict            # Chart.js config object
    caption: str | None
    dark_colors: list[str]  # per-dataset colors for dark mode
    light_colors: list[str] # per-dataset colors for light mode


class Deliverable(TypedDict):
    name: str
    format: str
    status: Literal["available", "pending", "blocked"]
    download_type: Literal["base64_csv", "file_link", "embedded_view", "none"]
    download_payload: str | None
    filename: str | None
    import_guide: ImportGuide | None
    model_card_summary: ModelCardSummary | None


# ── New entities for updated spec ─────────────────────────────────────────────

class DataSource(TypedDict):
    name: str
    source: str
    date: str
    rows: int | None


class DataFreshnessMetadata(TypedDict):
    last_run: str
    next_scheduled_run: str
    model_versions: dict[str, str]
    data_sources: list[DataSource]
    score_coverage: float
    records_scored: int
    warnings: list[str]


class TrendPoint(TypedDict):
    period_label: str
    period_start: str
    value: float
    secondary_value: float | None


class WinBackSegment(TypedDict):
    segment_name: str
    criterion: str
    customer_count: int
    ltv_avg: float | None
    estimated_recoverable_revenue: float | None
    top_cancellation_reason: str | None
    pct_with_active_email: float | None
    action: str | None
    download_payload: str | None


class ScoreRecord(TypedDict):
    customer_id: str
    score: float
    tier: Literal["critical", "high", "medium", "low"]
    churn_type: str | None
    avg_ticket: float | None
    days_at_risk: int
    top_signal: str
    recommended_action: str
    account_name: str | None
    mrr: float | None
    days_to_renewal: int | None
    cs_owner: str | None


class CohortChannel(TypedDict):
    channel: str
    ltv_d30: float
    ltv_d90: float
    ltv_d180: float
    ltv_d365: float
    cac: float | None
    payback_days: int | None
    quality_stars: int
    retention_curve: list[float]
    budget_current: float | None
    budget_suggested: float | None
    budget_delta_pct: float | None
    expected_ltv_impact: float | None


class ScorecardRow(TypedDict):
    source: str
    completude: int       # 0-100
    consistencia: int     # 0-100
    temporalidade: int    # 0-100
    granularidade: int    # 0-100
    nota_geral: int       # 0-100
    status: Literal["ok", "warning", "blocked"]


class RFMSegment(TypedDict):
    name: str
    pct_of_base: float
    customer_count: int
    ltv_12m: float
    ltv_24m: float
    recommended_action: str
    dominant_acquisition_channel: str | None
    top_first_purchase_category: str | None
    avg_ticket: float | None


# ── Core entities ─────────────────────────────────────────────────────────────

class TaskSection(TypedDict):
    task_id: str
    label: str
    status: Literal["ready", "in_progress", "pending", "blocked"]
    status_note: str | None
    insights: list[InsightMetric]
    deliverables: list[Deliverable]
    charts: list[EmbeddedChart]
    score_records: list[ScoreRecord] | None
    churn_trend: list[TrendPoint] | None
    winback_segments: list[WinBackSegment] | None
    cohort_channels: list[CohortChannel] | None
    rfm_segments: list[RFMSegment] | None
    source_scorecard: list[ScorecardRow] | None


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
    freshness: DataFreshnessMetadata
    tasks: list[TaskSection]
    timeline: list[TimelineEvent]
    generated_at: str
