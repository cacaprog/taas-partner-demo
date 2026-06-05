"""Shared dataclasses for AQUIS-001 deliverables pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


# ── Errors ───────────────────────────────────────────────────────────────────

class MissingInputDataError(FileNotFoundError):
    """Required input file not found before deliverables generation."""


# ── Engagement ────────────────────────────────────────────────────────────────

@dataclass
class EngagementConfig:
    case_id: str
    icp: str                  # "saas" | "ecommerce"
    analyst: str
    client_label: str
    engagement_date: str      # ISO date string


# ── ICP / Vertical ────────────────────────────────────────────────────────────

@dataclass
class VerticalConfig:
    icp: str
    report_template_path: Path
    icp_score_columns: list[str]
    auc_threshold: float
    precision_threshold: float
    integration_context: str
    feature_labels: dict[str, str]
    feature_categories: dict[str, str]
    approach_overrides: dict
    approach_defaults: dict[str, str]
    avg_deal_value_brl: float
    conversion_delta: float


# ── Manifest ──────────────────────────────────────────────────────────────────

@dataclass
class ManifestEntry:
    path: str
    size_bytes: int
    pii_clean: bool
    page_count: int | None = None
    gate_pass: bool | None = None


@dataclass
class DeliverableManifest:
    case_id: str
    icp: str
    generated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    entries: list[ManifestEntry] = field(default_factory=list)
