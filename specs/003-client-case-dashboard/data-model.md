# Data Model: Client Case Dashboard

**Feature**: 003-client-case-dashboard | **Date**: 2026-05-29

This document defines the in-memory data structures used by the dashboard generator. These are Python TypedDicts (or dataclasses). No new persistent storage is introduced — the generator reads from existing pipeline artifacts.

---

## Entity: DashboardContext

The top-level context object passed to the Jinja2 template.

```python
class DashboardContext(TypedDict):
    case: CaseSummary
    freshness: DataFreshnessMetadata
    tasks: list[TaskSection]
    timeline: list[TimelineEvent]
    generated_at: str       # ISO 8601 date string
```

---

## Entity: CaseSummary

Case-level metadata shown in the dashboard header.

```python
class CaseSummary(TypedDict):
    case_id: str             # e.g., "dp-pet-001"
    vertical: str            # e.g., "E-commerce Pet"
    status: str              # human-readable status label
    contracted_tasks: list[str]  # e.g., ["DIAG-001", "RETEN-001", "AQUIS-002"]
    project_start: str       # ISO date
    primary_contact: str     # e.g., "Cairo Cananéa, Conectivo"
```

---

## Entity: TaskSection

One section of the dashboard, one per contracted task.

```python
class TaskSection(TypedDict):
    task_id: str             # e.g., "RETEN-001"
    label: str               # human-readable: "Retenção de Clientes"
    status: Literal["ready", "in_progress", "pending", "blocked"]
    status_note: str | None  # shown when blocked or in_progress
    insights: list[InsightMetric]
    deliverables: list[Deliverable]
    charts: list[EmbeddedChart]
    # Module-specific rich data (present only for relevant task_id)
    score_records: list[ScoreRecord] | None          # RETEN-001, AQUIS-001
    churn_trend: list[TrendPoint] | None             # RETEN-001
    winback_segments: list[WinBackSegment] | None    # RETEN-001
    cohort_channels: list[CohortChannel] | None      # AQUIS-002
    rfm_segments: list[RFMSegment] | None            # EXPAN-001
```

---

## Entity: InsightMetric

A key finding surfaced inline on the dashboard without requiring the client to open a file.

```python
class InsightMetric(TypedDict):
    label: str          # e.g., "Clientes em risco crítico"
    value: str          # e.g., "347" or "R$ 1.2M"
    unit: str | None    # e.g., "clientes", "%" — shown below value
    emphasis: Literal["neutral", "positive", "warning", "danger"]
```

**Per-task insight sets:**

| Task | Insights surfaced |
|------|-------------------|
| DIAG-001 | Sources assessed, readiness verdict, data risk count |
| RETEN-001 | Total customers scored, count per risk segment (4), score date, valid until |
| AQUIS-002 | Top channel by LTV, D30/D90/D180/D365 values for top channel, budget reallocation headline |
| AQUIS-001 | Counts per priority tier (hot/warm/nurture/suppress), top recommended SDR action |
| EXPAN-001 | Customers per RFM segment, projected LTV uplift for high-value tier, segment % of active base |

---

## Entity: Deliverable

A downloadable or viewable output artifact accessible from the dashboard.

```python
class Deliverable(TypedDict):
    name: str               # e.g., "Score File de Churn"
    format: str             # e.g., "CSV", "PDF", "HTML"
    status: Literal["available", "pending", "blocked"]
    download_type: Literal["base64_csv", "file_link", "embedded_view", "none"]
    download_payload: str | None  # base64 string for CSV; relative path for file_link
    filename: str | None    # suggested download filename
    import_guide: ImportGuide | None  # shown for score files
    model_card_summary: ModelCardSummary | None  # shown for score files
```

---

## Entity: ImportGuide

Collapsible 3-step import instructions tailored to the client's ESP/CRM.

```python
class ImportGuide(TypedDict):
    esp_name: str           # e.g., "Klaviyo", "HubSpot"
    steps: list[str]        # max 3 steps, plain language
```

---

## Entity: ModelCardSummary

Collapsible model metadata shown inline for score file deliverables.

```python
class ModelCardSummary(TypedDict):
    algorithm: str          # plain language: e.g., "Gradient Boosting"
    key_features: list[str] # top 3 features, business names
    auc_roc: float
    performance_tier: str   # e.g., "Forte (AUC 0.76)"
    score_date: str         # ISO date
    valid_until: str        # ISO date (score_date + 30d)
    model_version: str
```

---

## Entity: EmbeddedChart

A Chart.js chart definition. The Python generator produces the `config` JSON object; the Jinja2 template renders it as `new Chart(document.getElementById(chart_id), config)`.

```python
class EmbeddedChart(TypedDict):
    chart_id: str           # unique id matching a <canvas> element
    title: str
    config: dict            # Chart.js config object (type, data, options)
    caption: str | None
```

**Charts per task:**

| Task | Chart | Type |
|------|-------|------|
| RETEN-001 | 12-week churn rate + MRR at risk trend | line (dual axis) |
| RETEN-001 | Risk distribution (Critical/High/Medium/Low) | horizontal bar |
| RETEN-001 | Score distribution histogram | bar |
| RETEN-001 (SaaS) | MRR by risk tier | doughnut |
| AQUIS-002 | LTV by channel at D30/D90/D180/D365 | grouped bar |
| AQUIS-002 | Retention curve by channel (M1–M12) | line (multi-series) |
| EXPAN-001 | Customers and revenue by RFM segment | stacked bar |
| EXPAN-001 | Pareto: cumulative revenue vs. customer base | line |
| EXPAN-001 | Projected LTV 12m vs. 24m by segment | grouped bar |
| AQUIS-001 | Lead count by priority tier | doughnut |
| AQUIS-001 | Hot + Warm pipeline evolution (12 weeks) | stacked area |
| DIAG-001 | Data quality score by source | horizontal bar |

---

## Entity: DataFreshnessMetadata

Per-run freshness data shown in the global header freshness indicator.

```python
class DataFreshnessMetadata(TypedDict):
    last_run: str                    # ISO 8601 datetime
    next_scheduled_run: str          # ISO 8601 datetime
    model_versions: dict[str, str]   # {"RETEN-001": "v1.2.0", ...}
    data_sources: list[DataSource]
    score_coverage: float            # 0.0–1.0
    records_scored: int
    warnings: list[str]
```

```python
class DataSource(TypedDict):
    name: str           # e.g., "orders", "esp_events"
    source: str         # e.g., "VTEX export", "Klaviyo API"
    date: str           # ISO date of last extract
    rows: int | None
```

**Freshness status derivation** (from spec §4.1 and §5.5):

| Status | Condition | Indicator color |
|--------|-----------|-----------------|
| `updated` | last_run < 7 days (weekly) or < 35 days (monthly) | `--success` |
| `attention` | 7–14 days (weekly) or 35–45 days (monthly) | `--warning` |
| `stale` | > 14 days (weekly) or > 45 days (monthly) | `--danger` |
| `processing` | run in progress | `--info` (pulsing) |

---

## Entity: TrendPoint

A single data point in a 12-week (weekly) or 12-month (monthly) trend series.

```python
class TrendPoint(TypedDict):
    period_label: str       # e.g., "S-11", "Esta sem.", "dez/25"
    period_start: str       # ISO date
    value: float            # primary axis value
    secondary_value: float | None  # e.g., MRR at risk on secondary axis
```

---

## Entity: WinBackSegment

A segment in the win-back pipeline (RETEN-001).

```python
class WinBackSegment(TypedDict):
    segment_name: str           # e.g., "Reativação prioritária"
    criterion: str              # plain language criterion
    customer_count: int
    ltv_avg: float | None
    estimated_recoverable_revenue: float | None
    top_cancellation_reason: str | None
    pct_with_active_email: float | None
    action: str | None
    download_payload: str | None  # base64 CSV for this segment
```

**Standard segments** (per spec §4.3.4):

| Segment | Criterion |
|---------|-----------|
| Reativação prioritária | LTV alto + inativo 90–180d |
| Ex-assinantes recentes | Cancelou < 60d |
| Inativos médios | 180–365d |
| Última chance | > 365d |
| Suprimir | LTV < threshold (no action) |

---

## Entity: ScoreRecord

A single row in the interactive score table (RETEN-001 or AQUIS-001).

```python
class ScoreRecord(TypedDict):
    customer_id: str            # anonymized
    score: float                # 0.0–1.0
    tier: Literal["critical", "high", "medium", "low"]
    churn_type: str | None      # "produto" / "operacional" / "unclear" (Ecomm only)
    avg_ticket: float | None
    days_at_risk: int
    top_signal: str             # plain language top feature
    recommended_action: str
    # SaaS-only fields
    account_name: str | None
    mrr: float | None
    days_to_renewal: int | None
    cs_owner: str | None
```

---

## Entity: CohortChannel

One row in the AQUIS-002 LTV-by-channel table.

```python
class CohortChannel(TypedDict):
    channel: str
    ltv_d30: float
    ltv_d90: float
    ltv_d180: float
    ltv_d365: float
    cac: float | None
    payback_days: int | None
    quality_stars: int          # 1–3
    retention_curve: list[float]  # monthly retention % M1–M12
    budget_current: float | None
    budget_suggested: float | None
    budget_delta_pct: float | None
    expected_ltv_impact: float | None
```

---

## Entity: RFMSegment

One segment card in the EXPAN-001 module.

```python
class RFMSegment(TypedDict):
    name: str               # e.g., "Champion", "At Risk", "Lost"
    pct_of_base: float
    customer_count: int
    ltv_12m: float
    ltv_24m: float
    recommended_action: str
    dominant_acquisition_channel: str | None
    top_first_purchase_category: str | None
    avg_ticket: float | None
```

---

## Entity: TimelineEvent

A milestone in the case lifecycle for the timeline section.

```python
class TimelineEvent(TypedDict):
    phase: str              # e.g., "DIAG-001 Delivery"
    planned_date: str       # ISO date
    actual_date: str | None # ISO date or None if not yet completed
    status: Literal["completed", "in_progress", "upcoming", "overdue"]
    note: str | None        # shown for overdue or blocked phases
```

---

## State Transitions

The `TaskSection.status` field follows these transitions (driven by `tracker/cases.yaml`):

```
pending → in_progress → ready
any → blocked (when gate fails or data is missing)
```

A task section with `status == "pending"` renders with muted styling and no download buttons. A section with `status == "blocked"` renders with an explanatory note in plain language (no technical jargon).

---

## Source → Entity Mapping

| Source File | Entity populated |
|-------------|-----------------|
| `tracker/cases.yaml` | `CaseSummary`, `TimelineEvent`, `TaskSection.status` |
| `cases/{id}/qa/gate1_report.json` | `TaskSection[DIAG-001].insights`, `TaskSection[DIAG-001].status` |
| `cases/{id}/outputs/scorecard.json` | `TaskSection[DIAG-001].insights` |
| `cases/{id}/qa/gate3_report.json` | `ModelCardSummary.auc_roc`, `ModelCardSummary.performance_tier` |
| `cases/{id}/qa/gate4_report.json` | `TaskSection[*].status` for output completeness |
| `cases/{id}/qa/metrics.json` | `InsightMetric` values for RETEN/AQUIS tasks |
| `cases/{id}/qa/model_card.md` | `ModelCardSummary.key_features`, `ModelCardSummary.algorithm` |
| `cases/{id}/outputs/churn_scores.csv` | `ScoreRecord[]`, `InsightMetric` (segment counts), `Deliverable.download_payload` |
| `cases/{id}/outputs/churn_history.parquet` | `TrendPoint[]` (12-week churn + MRR series) |
| `cases/{id}/outputs/winback_segments.csv` | `WinBackSegment[]` |
| `cases/{id}/outputs/channel_ranking.csv` | `InsightMetric` (top channel headline) |
| `cases/{id}/outputs/cohort_by_channel.parquet` | `CohortChannel[]` (LTV table + retention curves) |
| `cases/{id}/outputs/segments_score_file.csv` | `RFMSegment[]` |
| `cases/{id}/outputs/dashboard_meta.json` | `DataFreshnessMetadata` |
