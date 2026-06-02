"""Shared dataclasses for AQUIS-002 deliverables pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Literal


# ── Errors ──────────────────────────────────────────────────────────────────

class MissingInputDataError(FileNotFoundError):
    """Required parquet input file not found."""


class InsufficientChannelDataError(ValueError):
    """Fewer than 3 channels have sufficient cohort data."""


class DeliverablePageLimitError(ValueError):
    """Entregavel 4 PDF exceeds the 15-page limit."""


# ── Engagement ───────────────────────────────────────────────────────────────

@dataclass
class EngagementConfig:
    case_id: str
    vertical: str
    client_label: str
    analyst: str
    engagement_date: str
    cac_by_channel: dict[str, float] = field(default_factory=dict)
    utm_coverage_pct: float | None = None
    monthly_investment_by_channel: dict[str, float] = field(default_factory=dict)


# ── ICP Configuration ────────────────────────────────────────────────────────

@dataclass
class IcpConfig:
    vertical: str
    icp_label: str
    cohort_metric_label: str
    matrix_y_axis_label: str
    ltv_cac_healthy_ratio: float
    retention_m3_range: tuple[float, float]
    retention_m12_range: tuple[float, float]
    payback_typical_months: tuple[int, int]
    nrr_healthy: float | None
    nrr_excellent: float | None
    churn_monthly_alert: float | None
    exception_91_text: str
    exception_92_text: str
    benchmark_box_text: str
    report_template_path: Path


# ── Cohort ───────────────────────────────────────────────────────────────────

@dataclass
class CohortSeries:
    channel: str
    n_customers: int
    retention_m1: float | None = None
    retention_m3: float | None = None
    retention_m6: float | None = None
    retention_m12: float | None = None
    revenue_m1: float | None = None
    revenue_m3: float | None = None
    revenue_m6: float | None = None
    revenue_m12: float | None = None
    has_sufficient_data: bool = True


# ── Channel Summary ──────────────────────────────────────────────────────────

@dataclass
class ChannelSummary:
    channel: str
    cac_brl: float | None = None
    ltv_12m_brl: float | None = None
    ltv_24m_brl: float | None = None
    payback_months: float | None = None
    ltv_cac_ratio: float | None = None
    nrr_12m: float | None = None
    is_insufficient: bool = False


# ── Budget Matrix ────────────────────────────────────────────────────────────

@dataclass
class BudgetMatrixPoint:
    channel: str
    x_value: float | None = None
    y_value: float | None = None
    quadrant: Literal["scale", "optimize", "review", "pause"] | None = None
    recommendation_text: str = ""


# ── Exception Flags ───────────────────────────────────────────────────────────

@dataclass
class ExceptionFlags:
    utm_coverage_low: bool = False
    all_channels_ltv_below_cac: bool = False


# ── PII ───────────────────────────────────────────────────────────────────────

@dataclass
class PiiDetection:
    pattern_type: str
    location: str
    sample: str


@dataclass
class PiiCheckReport:
    passed: bool
    detections: list[PiiDetection] = field(default_factory=list)
    checked_at: str = field(default_factory=lambda: datetime.now().isoformat())


# ── Manifest ─────────────────────────────────────────────────────────────────

@dataclass
class DeliverableManifest:
    case_id: str
    vertical: str
    generated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    pii_check: Literal["PASSED", "FAILED", "SKIPPED"] = "SKIPPED"
    pii_detections: list[dict] = field(default_factory=list)
    page_count_e4: int | None = None
    page_limit_e4_ok: bool | None = None
    exception_flags: dict = field(default_factory=dict)
    files: list[str] = field(default_factory=list)
