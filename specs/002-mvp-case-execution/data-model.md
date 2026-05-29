# Data Model: MVP Internal Case Execution Platform

**Branch**: `002-mvp-case-execution` | **Date**: 2026-05-28

---

## Entity Overview

```
Case ──────────────────────────────┐
  ├── Task (1..5 per case)          │
  ├── Alert (0..N per case)         │
  └── PaymentStep (3 per case)      │
                                    │
Case owns:                          │
  ├── InputContract                 │
  ├── GateReport (1 per gate run)   │
  ├── ModelCard (1 per model)       │
  ├── ScoreFile                     │
  └── LearningRecord                │
                                    │
Shared across cases:               │
  ├── DataSchema (per vertical)     │
  └── TaskSpec (per task type)      │
```

---

## Primary Domain Entities

### Case

Represents a single Design Partner client engagement. Stored in `tracker/cases.yaml`
under the `cases:` list. One YAML record per case.

| Field | Type | Constraints |
|-------|------|-------------|
| `id` | str | `dp-{vertical}-{NNN}`; unique |
| `vertical` | str | `ecommerce-pet` \| `ecommerce-moda` \| `b2b-saas` |
| `client_slug` | str | Anonymized internal identifier |
| `status` | str | See State Machine below |
| `tasks` | list[Task] | 3–5 tasks per case based on vertical |
| `payment` | PaymentSchedule | 3-step payment milestone object |
| `alerts` | list[Alert] | Active alerts (cleared when resolved) |
| `notes` | str | Free-text internal notes |
| `created_at` | date | ISO 8601 |
| `data_received_at` | date \| null | When client data arrived |
| `closed_at` | date \| null | When CASE_CLOSED status was set |

**State Machine**:

```
ONBOARDING
  → DATA_RECEIVED       (client data files confirmed present)
  → DIAG_IN_PROGRESS    (DIAG-001 execution started)
  → DIAG_DELIVERED      (DIAG-001 output delivered to client)
  → TASKS_KICKOFF       (main tasks approved to start)
  → TASKS_IN_PROGRESS   (main task execution underway)
  → QA_REVIEW           (all main tasks complete, Gates 3+4 running)
  → HANDOFF             (client handoff session scheduled/complete)
  → FEEDBACK_SCHEDULED  (Design Partner feedback session booked)
  → CASE_CLOSED         (Learning Record complete, all payments received)

Exception states (can transition from any active state):
  → DATA_BLOCKED        (client data not received by D+2)
  → QA_FAILED           (any quality gate blocked — rework required)
  → SCOPE_CHANGE        (scope change request pending approval)
```

---

### Task

A contracted unit of delivery within a case. Nested under Case in `cases.yaml`.

| Field | Type | Constraints |
|-------|------|-------------|
| `id` | str | `DIAG-001` \| `RETEN-001` \| `AQUIS-001` \| `AQUIS-002` \| `EXPAN-001` |
| `status` | str | `pending` \| `in_progress` \| `delivered` \| `blocked` |
| `started_at` | date \| null | When execution began |
| `deadline` | date | Must be set at case creation |
| `delivered_at` | date \| null | When output was delivered to client |
| `depends_on` | str \| null | Task ID this task depends on (usually DIAG-001) |

**Task-to-vertical mapping**:

| Task | Pet | Moda | SaaS |
|------|-----|------|------|
| DIAG-001 | ✅ | ✅ | ✅ |
| RETEN-001 | ✅ | ✅ | ✅ |
| AQUIS-002 | ✅ | — | — |
| EXPAN-001 | — | ✅ | — |
| AQUIS-001 | — | — | ✅ |

---

### Alert

A structured notification requiring Cairo's action. Stored in `cases.yaml` under
the case's `alerts:` list. Cleared (removed) once the required action is taken.

| Field | Type | Constraints |
|-------|------|-------------|
| `id` | str | `{case_id}-{alert_type}-{YYYYMMDD}` |
| `type` | str | `DATA_DELAY` \| `DEADLINE_RISK` \| `QA_FAILED` \| `KICKOFF_TRIGGER` \| `HANDOFF_TRIGGER` |
| `message` | str | Human-readable action description |
| `created_at` | datetime | When alert was generated |
| `resolved_at` | datetime \| null | When Cairo cleared the alert |

**Alert trigger rules**:

| Alert Type | Trigger Condition |
|-----------|-------------------|
| `DATA_DELAY` | Case in ONBOARDING and `data_received_at` is null and today > `created_at + 2 business days` |
| `DEADLINE_RISK` | Task `status != delivered` and `deadline - today <= 2 business days` |
| `QA_FAILED` | Any GateReport with `status: BLOCKED` exists in `qa/` |
| `KICKOFF_TRIGGER` | Task DIAG-001 transitions to `delivered` |
| `HANDOFF_TRIGGER` | All main tasks (non-DIAG) transition to `delivered` |

---

### PaymentSchedule

Embedded in Case. Tracks the 3-step milestone payment structure.

| Field | Type | Constraints |
|-------|------|-------------|
| `step_1` | PaymentStep | Onboarding payment |
| `step_2` | PaymentStep | Due on DIAG-001 delivery |
| `step_3` | PaymentStep | Due on handoff completion |

**PaymentStep**:

| Field | Type | Constraints |
|-------|------|-------------|
| `amount` | float | R$ value; > 0 |
| `status` | str | `pending` \| `received` \| `overdue` |
| `date` | date \| null | Date received; null until payment confirmed |

---

### GateReport

Written to `cases/{case-id}/qa/gate{N}_report.json` by quality gate scripts.

| Field | Type | Constraints |
|-------|------|-------------|
| `case_id` | str | |
| `task_id` | str | Which task triggered this gate |
| `gate` | int | 1 \| 2 \| 3 \| 4 |
| `timestamp` | datetime | ISO 8601 |
| `status` | str | `PASSED` \| `BLOCKED` \| `PASSED_WITH_WARNINGS` |
| `checks` | list[GateCheck] | One entry per validation check |
| `warnings` | list[str] | Non-blocking issues |
| `blocking_issues` | list[str] | Issues that caused BLOCKED status |
| `reviewer` | str | Always "Cairo Cananéa" at MVP |
| `decision` | str | `APPROVED_FOR_DELIVERY` \| `BLOCKED_PENDING_REVIEW` \| `APPROVED_WITH_CAVEATS` |

**GateCheck**:

| Field | Type | Constraints |
|-------|------|-------------|
| `name` | str | Check identifier (e.g., `auc_roc`, `customer_id_fill_rate`) |
| `value` | float \| null | Measured value |
| `threshold` | float \| null | Configured threshold |
| `passed` | bool | Whether the check passed |
| `note` | str \| null | Optional explanation |

---

### ScoreFile

The primary client deliverable. Written to `cases/{case-id}/outputs/`.

**E-commerce schema** (Pet + Moda, file: `churn_scores.csv`):

| Column | Type | Constraints |
|--------|------|-------------|
| `customer_id` | str | Unique; may be null for guest-checkout rows (excluded from score file) |
| `customer_email` | str | Required for ESP import |
| `churn_score` | float | 0.000–1.000 |
| `risk_segment` | str | `low` \| `medium` \| `high` \| `critical` |
| `recommended_action` | str | ≤ 80 characters |
| `model_version` | str | `reten-001-v{N}` |
| `score_date` | date | Generation date |
| `valid_until` | date | `score_date + 30 days` |
| `churn_type` | str | Pet only: `product` \| `operational` \| `unclear` |
| `ltv_12m_projected` | float | Moda only: projected 12-month LTV |
| `rfm_segment` | str | Moda only: `champion` \| `loyal` \| `at_risk` \| `lost` \| `new` |

**SaaS schema** (file: `churn_scores_saas.csv`):

| Column | Type | Constraints |
|--------|------|-------------|
| `account_id` | str | |
| `account_name` | str | |
| `mrr` | float | |
| `plan` | str | |
| `churn_score` | float | 0.000–1.000 |
| `risk_segment` | str | `low` \| `medium` \| `high` \| `critical` |
| `renewal_date` | date | |
| `days_until_renewal` | int | Calculated at score generation time |
| `cs_owner` | str | |
| `recommended_action` | str | `QBR urgente` \| `feature adoption call` \| `escalada AE` \| `monitorar` |
| `model_version` | str | `reten-001-saas-v{N}` |
| `score_date` | date | |

**Lead score file** (SaaS, AQUIS-001, file: `lead_scores.csv`):

| Column | Type | Constraints |
|--------|------|-------------|
| `lead_id` | str | |
| `lead_score` | float | 0.000–1.000 |
| `priority_tier` | str | `hot` \| `warm` \| `nurture` \| `suppress` |
| `model_version` | str | |
| `score_date` | date | |

---

### InputContract

Markdown document at `cases/{case-id}/spec/input-contract.md`. Filled by Cairo
during the onboarding call.

**Required sections**:
1. Data sources declared vs. received (table: source, expected format, received?, quality, notes)
2. Critical fields verified (table: field, present?, fill_rate%, threshold, approved?)
3. Viability decision: APROVADO \| APROVADO COM RESSALVAS \| BLOQUEADO + justification

**Invariant**: A case may not transition past DATA_RECEIVED until InputContract has
a completed viability decision row.

---

### ModelCard

Markdown document at `cases/{case-id}/qa/model_card.md`. Written after Gate 3 passes.

**Required fields**: algorithm, feature list, training data period, test AUC, Precision@Top20%,
KS statistic, Brier Score, top 3 features with business explanation, limitations, validity period.

---

### LearningRecord

Markdown document at `cases/{case-id}/feedback/learning_record.md`. Required before
CASE_CLOSED.

**Required sections**:
1. Data problems encountered (unanticipated vs. anticipated)
2. Model performance table (metric, value, threshold, delta)
3. Timeline deviations (stage, planned, actual, cause, mitigation)
4. Client feedback synthesis (positives, improvements, action/decision generated)
5. Catalog update recommendations (≥ 1 item; categorized as Input Contract / Acceptance Criteria / Deliverable / Runbook)

---

## Filesystem Layout

```
cases/
└── {case-id}/                          # e.g., dp-pet-001
    ├── spec/
    │   ├── task-spec-{TASK_ID}.md      # immutable copy of task spec
    │   └── input-contract.md           # filled at onboarding
    ├── data/
    │   ├── raw/                        # gitignored
    │   ├── interim/                    # cleaned, not final
    │   └── processed/                  # model-ready parquet files
    ├── notebooks/                      # internal exploration only
    ├── src/                            # production task scripts
    ├── models/                         # serialized models + metrics.json
    ├── outputs/                        # client deliverables
    │   ├── {TASK_ID}-report.md
    │   ├── {TASK_ID}-report.pdf
    │   ├── churn_scores.csv
    │   └── dashboard_churn.html
    ├── qa/
    │   ├── gate1_report.json
    │   ├── gate2_report.json
    │   ├── gate3_report.json
    │   ├── gate4_report.json
    │   ├── model_card.md
    │   ├── injected_issues.json        # from synthetic data generator
    │   └── schema_errors.json
    └── feedback/
        └── learning_record.md

shared/
├── schemas/
│   ├── ecomm_orders.py                 # pandera schemas for e-commerce
│   └── saas_accounts.py               # pandera schemas for SaaS
├── validators/
│   ├── gate1.py                        # Input Validation gate
│   ├── gate2.py                        # Feature Quality gate
│   ├── gate3.py                        # Model Performance gate
│   └── gate4.py                        # Output Completeness gate
├── templates/
│   ├── diag_report_template.md
│   ├── reten_playbook_template.md
│   └── learning_record_template.md
└── benchmarks/
    └── task_benchmarks.json            # AUC, runtime, etc. per task type

tracker/
├── cases.yaml                          # authoritative case + task state
└── learnings.md                        # consolidated cross-case learnings

scripts/
├── new-case.sh                         # bootstraps case directory structure
├── validate-inputs.py                  # runs Gate 1 on a case
├── quality-gate.py                     # runs any gate (--case-id --gate N)
├── update-tracker.py                   # updates cases.yaml + evaluates alerts
└── check-prerequisites.sh             # verifies Python, pandoc, etc.
```
