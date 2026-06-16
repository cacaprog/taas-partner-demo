from __future__ import annotations
from typing import Literal, TypedDict


class MetricBox(TypedDict):
    """Single metric box: label (≤4 words), value, accent color."""
    label: str
    value: str
    accent: Literal["blue", "amber", "gray", "neutral"]


class PanelVerdict(TypedDict):
    """Panel 01: Headline and 3-4 metrics."""
    headline: str
    metrics: list[MetricBox]


class PredictorBar(TypedDict):
    """Predictor bar: label + relative importance (0.0–1.0)."""
    label: str
    relative_importance: float


class PerformanceItem(TypedDict):
    """Performance item: label, value, optional benchmark."""
    label: str
    value: str
    benchmark: str | None


class InsightBlockA(TypedDict):
    """Gap description + impact description."""
    gap_description: str
    impact_description: str


class InsightBlockB(TypedDict):
    """Predictors (max 3), performance items, calibration note (E-commerce only)."""
    predictors: list[PredictorBar]
    performance_items: list[PerformanceItem]
    calibration_note: str | None


class PanelInsights(TypedDict):
    """Panel 02: Block A (gap + impact) + Block B (predictors + performance)."""
    block_a: InsightBlockA
    block_b: InsightBlockB


class ActionRow(TypedDict):
    """Action row: tier, count, role, action, deadline, urgency, color, automation restriction."""
    tier_label: str
    count: int | None
    role: str
    action: str
    deadline: str
    urgency_tag: str | None
    color_tier: Literal["blue", "amber", "gray"]
    automation_restriction: bool


class PanelActions(TypedDict):
    """Panel 03: List of action rows (max 4)."""
    rows: list[ActionRow]


class DownloadButton(TypedDict):
    """Download button: label, action, is_primary flag."""
    label: str
    action: str
    is_primary: bool


class PanelData(TypedDict):
    """Panel 04: Record metadata + download buttons."""
    record_count: int
    record_type: str
    integration_target: str
    model_date: str
    lgpd_note: str
    buttons: list[DownloadButton]


class ReportContext(TypedDict):
    """Root context object for Universal Output Template — TaaS Catalog Reports."""
    client_name: str
    task_id: str
    task_title: str
    icp: Literal["b2b_saas", "ecommerce"]
    model_date: str
    panel_verdict: PanelVerdict
    panel_insights: PanelInsights
    panel_actions: PanelActions
    panel_data: PanelData
