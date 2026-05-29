# Data Model: Client Case Dashboard

**Feature**: 003-client-case-dashboard | **Date**: 2026-05-29

This document defines the in-memory data structures used by the dashboard generator. These are Python TypedDicts (or dataclasses). No new persistent storage is introduced — the generator reads from existing pipeline artifacts.

---

## Entity: DashboardContext

The top-level context object passed to the Jinja2 template.

```python
class DashboardContext(TypedDict):
    case: CaseSummary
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

A Plotly chart rendered in Python and embedded as an HTML div.

```python
class EmbeddedChart(TypedDict):
    chart_id: str           # unique id for the div
    title: str
    html_div: str           # result of plotly.io.to_html(full_html=False, ...)
    caption: str | None
```

**Charts per task:**

| Task | Chart |
|------|-------|
| RETEN-001 | Risk segment distribution (donut) |
| RETEN-001 | Score distribution histogram |
| AQUIS-002 | LTV by channel at D30/D90/D180/D365 (grouped bar) |
| AQUIS-002 | Payback by channel (horizontal bar) |
| EXPAN-001 | Customers and revenue by RFM segment (stacked bar) |
| EXPAN-001 | Projected LTV 12m vs. 24m by segment (grouped bar) |
| AQUIS-001 | Lead count by priority tier (donut) |
| DIAG-001 | Data quality score by source (horizontal bar) |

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
| `cases/{id}/outputs/churn_scores.csv` | `InsightMetric` (segment counts), `EmbeddedChart` data, `Deliverable.download_payload` |
| `cases/{id}/outputs/channel_ranking.csv` | `InsightMetric` (top channel), `EmbeddedChart` data (AQUIS-002) |
| `cases/{id}/qa/model_card.md` | `ModelCardSummary.key_features`, `ModelCardSummary.algorithm` |
