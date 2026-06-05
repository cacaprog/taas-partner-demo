# Data Model: DIAG-001 PDF Deliverables Generator

**Branch**: `005-diag001-pdf-deliverables`
**Date**: 2026-06-02

---

## Entities

### EngagementConfig

Represents one DIAG-001 engagement configuration. Passed as the primary input to the pipeline.

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `case_id` | `str` | ✅ | Namespaces all outputs: `cases/{case_id}/` |
| `vertical` | `Literal["ecommerce-pet","ecommerce-moda","b2b-saas"]` | ✅ | Selects ICP config |
| `client_label` | `str` | ✅ | Non-PII client reference (e.g., "Cliente A") |
| `declared_objective` | `str` | ✅ | Client's stated business problem |
| `analyst` | `str` | ✅ | Analyst name (appears in report footer) |
| `engagement_date` | `date` | ✅ | Date of engagement start |
| `dimension_weights` | `dict[str, float]` | Optional | Overrides for composite score weights; must sum to 1.0 |
| `dpa_confirmed` | `bool` | Optional | Data Processing Agreement confirmed; default `False` |

---

### DataSource

One declared data source within the engagement. Multiple sources per engagement.

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `source_name` | `str` | ✅ | e.g., `"orders.csv"`, `"HubSpot CRM"` |
| `system_type` | `str` | ✅ | e.g., `"transactional"`, `"CRM"`, `"ESP"`, `"product_usage"` |
| `data_format` | `str` | ✅ | e.g., `"CSV"`, `"XLSX"`, `"Parquet"`, `"BigQuery export"` |
| `estimated_rows` | `int` | ✅ | Row count in the supplied extract |
| `update_frequency` | `str` | ✅ | e.g., `"daily"`, `"monthly"`, `"one-time extract"` |
| `history_months` | `float` | ✅ | Length of history in months |
| `fields` | `list[FieldInfo]` | ✅ | List of available fields with fill rates |
| `overlaps_with` | `list[str]` | Optional | Other source names this source shares identifiers with |
| `gaps` | `list[str]` | Optional | Fields expected but absent (by ICP config) |

---

### FieldInfo

One field (column) within a DataSource.

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `field_name` | `str` | ✅ | Column name |
| `data_type` | `str` | ✅ | e.g., `"string"`, `"integer"`, `"datetime"`, `"float"` |
| `fill_rate` | `float` | ✅ | 0.0–1.0, fraction of non-null values |
| `is_critical` | `bool` | ✅ | Whether this field is required by ICP config |
| `pii_flag` | `bool` | Optional | True if field name or values match PII patterns |

---

### QualityDimension

One of the five scored quality dimensions per DataSource.

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `source_name` | `str` | ✅ | FK → DataSource.source_name |
| `dimension` | `Literal["completude","consistencia","temporalidade","granularidade","lgpd_conformidade"]` | ✅ | |
| `score` | `float` | ✅ | 0–100 |
| `weight` | `float` | ✅ | Contribution to composite; derived from `EngagementConfig.dimension_weights` |
| `justification` | `str` | ✅ | Written rationale; required — blocks generation if empty |

**Composite score**: `round(sum(d.score * d.weight for d in dimensions), 1)` — one value per DataSource, then averaged across sources for the engagement-level composite.

---

### ViabilityEntry

One catalog task evaluated in the viability matrix.

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `task_id` | `str` | ✅ | e.g., `"RETEN-001"`, `"AQUIS-001"` |
| `task_name` | `str` | ✅ | Human-readable name in Portuguese |
| `status` | `Literal["green","yellow","red"]` | ✅ | 🟢 Viável / 🟡 Condicional / 🔴 Inviável agora |
| `unmet_preconditions` | `list[str]` | ✅ | Empty list if `status == "green"` |
| `remediation_effort` | `str` | ✅ | e.g., `"Pode iniciar em 2 semanas"`, `"60–90 dias para acúmulo"` |
| `blocking_signals` | `list[str]` | Optional | Specific risk signals that triggered yellow/red |

**Automatic rules** (applied by `vertical_config.py`):
- E-commerce: `customer_id_fill < 0.60` → RETEN-001 and EXPAN-001 set to `"yellow"`; `< 0.40` → `"red"`
- E-commerce: `channel_source_fill < 0.70` → AQUIS-002 set to `"red"`
- B2B SaaS: no product usage data → RETEN-001 set to `"yellow"`
- B2B SaaS: `mrr_mismatch = True` → all LTV-based tasks set to `"yellow"`

---

### DataGap

One identified gap in the remediation roadmap.

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `gap_id` | `str` | ✅ | Sequential ID: `GAP-001`, `GAP-002`, … |
| `priority_rank` | `int` | ✅ | 1 = highest impact |
| `root_cause` | `str` | ✅ | Description of why this gap exists |
| `internal_option` | `str` | ✅ | Remediation path using client's own team |
| `external_option` | `str` | ✅ | Remediation path via Conectivo or third party |
| `effort_estimate` | `str` | ✅ | e.g., `"15 dias"`, `"4–6 semanas"` |
| `upstream_deps` | `list[str]` | Optional | Gap IDs that must be resolved first |
| `downstream_tasks` | `list[str]` | Optional | Catalog task IDs unlocked by resolving this gap |
| `roadmap_day` | `int` | Optional | Day 1–90 when this gap's remediation begins |

---

### HandoffSession

Tracks the Entregável 5 session lifecycle.

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `case_id` | `str` | ✅ | FK → EngagementConfig.case_id |
| `scheduled_datetime` | `datetime` | ✅ | Confirmed session start |
| `decisor_confirmed` | `bool` | ✅ | Whether the primary client decision-maker confirmed attendance |
| `recording_link` | `str` | Optional | URL of session recording; populated post-session |
| `recording_deadline` | `datetime` | ✅ | Computed: `scheduled_datetime + 24 hours` |
| `recording_overdue` | `bool` | ✅ | Computed: `now() > recording_deadline and recording_link is None` |

---

## State Transitions

```
EngagementConfig
    │
    ├── [Gate 1 pass] ──────────────────────────────────────────────────────┐
    │                                                                        │
    ├── [PII check pass / DPA confirmed] ────────────────────────────────── ▼
    │                                                               GenerationAllowed
    │
    └── [PII detected and DPA not confirmed] ─────────────────────── GenerationBlocked

GenerationAllowed
    ├── → Entregável1_Pending → Entregável1_Generated
    ├── → Entregável2_Pending → [justifications complete?] → Entregável2_Generated
    ├── → Entregável3_Pending → Entregável3_Generated
    ├── → Entregável4_Pending → Entregável4_Generated
    └── → MasterPDF_Pending → MasterPDF_Generated

MasterPDF_Generated → HandoffSession_Scheduled → HandoffSession_Completed
    └── [recording_link set within 24h?] → RecordingDelivered | RecordingOverdue
```

---

## Serialization Formats

| Entity | Serialization | Location |
|--------|--------------|----------|
| EngagementConfig | YAML (`engagement.yaml`) | `cases/{case_id}/spec/` |
| DataSource + FieldInfo | Derived from gate1 report + quality metrics JSON | `cases/{case_id}/qa/quality_report.json` |
| QualityDimension | Part of `scorecard_full.json` | `cases/{case_id}/outputs/diag001/` |
| ViabilityEntry | Part of `viability.json` | `cases/{case_id}/outputs/diag001/` |
| DataGap | Part of `roadmap.json` | `cases/{case_id}/outputs/diag001/` |
| HandoffSession | `05_handoff_meta.json` | `cases/{case_id}/outputs/diag001/` |
