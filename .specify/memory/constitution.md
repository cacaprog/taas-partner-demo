<!--
SYNC IMPACT REPORT
==================
Version change: (template) → 1.0.0
Bump type: MINOR — initial constitution establishment from unversioned template

Modified principles:
  All 6 principles are new (template had placeholder slots)

Added sections:
  - Core Principles (6 principles derived from MVP-SPEC-001 §1)
  - Technical Stack & Data Architecture (derived from MVP-SPEC-001 §5.3 and SYNTH-SPEC-001 §11)
  - Quality Gates & Acceptance Criteria (derived from MVP-SPEC-001 §3.3 and §6.3)
  - Governance

Removed sections:
  - N/A (first constitution)

Templates reviewed:
  - .specify/templates/plan-template.md ✅ compatible — "Constitution Check" section is
    dynamically resolved at plan creation time; no hard-coded gates to update.
  - .specify/templates/spec-template.md ✅ compatible — user story / requirements structure
    is technology-agnostic; aligns with P1 (spec-first) by design.
  - .specify/templates/tasks-template.md ✅ compatible — QA task types (logging, validation)
    align with P3 and P5; no structural changes required.

Follow-up TODOs:
  - None — all placeholders resolved.
-->

# Conectivo TaaS — Plataforma de Execução Design Partner Constitution

## Core Principles

### I. Spec-First, Code-Second

No component, script, or pipeline step MUST be developed before its interface contract
(input schema, output schema, and acceptance criteria) is documented and approved.
Implementation that precedes a contract is considered a protocol violation and MUST be
reverted or suspended until the contract exists.

**Rationale**: Premature implementation creates undocumented assumptions that propagate
through the pipeline. In a multi-case environment, uncontracted interfaces are the primary
source of cross-case contamination and rework.

### II. Case Isolation

Data, models, and outputs of one case MUST NEVER contaminate another case. Isolation is
enforced at two levels:

- **Physical**: Each case has its own directory tree under `cases/{case-id}/` with no
  shared mutable state. Shared utilities live in `shared/` and are read-only inputs.
- **Logical**: All artifacts are namespaced by `case_id`. Any function, class, or script
  that accepts a `case_id` parameter MUST refuse to operate across case boundaries.

**Rationale**: The three Design Partner cases run concurrently. A single data leak between
cases would corrupt model training, invalidate QA gates, and expose client data improperly.

### III. Traceability as Product

Every modeling decision, data anomaly, scope deviation, and deadline slip MUST be recorded
as a structured artifact — not embedded in code comments, notebook cells, or ephemeral logs.

- Modeling decisions → `qa/quality_report.json` or `feedback/learning_record.md`
- Data anomalies → `qa/schema_errors.json` and `qa/injected_issues.json`
- Deadline deviations → `tracker/cases.yaml` under the relevant task entry

**Rationale**: The internal platform exists simultaneously as an execution engine and as
an observation instrument that generates the empirical data for refining the TaaS catalog.
Unstructured notes are invisible to that feedback loop.

### IV. Deliverable vs. Process Artifact Separation

Notebooks, interim scripts, exploration logs, and model training artifacts are INTERNAL
process artifacts. Clients receive ONLY outputs that have a declared quality contract:

- Score files conforming to the documented schema (§4.2–4.3 of MVP-SPEC-001)
- Reports generated from the Markdown → PDF pipeline
- Dashboards that have passed the smoke test in QA Gate 4

No process artifact MUST ever be placed in `outputs/` or included in a handoff package
without first acquiring a quality contract and passing the relevant QA gate.

**Rationale**: Delivering internal artifacts creates support burden, reveals implementation
details that should remain proprietary, and undermines the quality signal of the handoff.

### V. Computational QA — Non-Negotiable

Every critical quality check MUST be coded as a deterministic assertion with an explicit,
numeric threshold. No quality decision may depend on subjective visual inspection.

The four mandatory gate points are:

| Gate | Trigger | Key threshold |
|------|---------|---------------|
| Gate 1 — Input Validation | Before DIAG-001 | 0 critical schema errors; history ≥ 18 months |
| Gate 2 — Feature Quality | Before model training | Missing rate ≤ 20%; PSI < 0.2; 0 leaking features |
| Gate 3 — Model Performance | Before score file generation | AUC-ROC ≥ 0.70; Lift @Decile 1 ≥ 2.0x |
| Gate 4 — Output Completeness | Before client handoff | Score file coverage ≥ 95%; dashboard smoke test pass |

A gate failure MUST block the pipeline. Bypassing a gate requires an explicit documented
decision in `qa/` and is subject to governance review.

**Rationale**: Subjective QA introduces variance across cases and cannot be reproduced or
audited. Clients have signed acceptance criteria; only computational assertions guarantee
those criteria are enforced consistently.

### VI. Structured Feedback Loop

Every completed case MUST produce a standardized Learning Record (`feedback/learning_record.md`)
before the case is closed. The record MUST cover:

- Data problems encountered vs. anticipated
- Model performance delta against thresholds
- Timeline deviations and their root causes
- Client feedback synthesis (from the Design Partner session)
- Recommended updates to the TaaS task catalog

The Learning Record is the primary product of the Design Partner program. Cases that deliver
outputs without a Learning Record are considered incomplete.

**Rationale**: The 30% discount granted to Design Partners is compensated by structured
learning, not just execution. Without the record, the program reduces to discounted
consulting with no catalog improvement signal.

## Technical Stack & Data Architecture

### Approved Stack

```
Language:           Python 3.11+
Data manipulation:  pandas 2.x, polars (large datasets)
ML:                 scikit-learn (baseline), lightgbm (production models)
Feature engineering: pandas, feature-engine
Schema validation:  pandera 0.18.x
Serialization:      joblib (models), parquet (processed datasets)
Visualization:      plotly (HTML/interactive), matplotlib (PDF)
Dashboards:         Looker Studio (shared link) or self-contained HTML
Reports:            Markdown → pandoc → PDF
Synthetic data:     faker 24.x, numpy, scipy, pyyaml
Secrets:            .env (never committed)
Version control:    Git (raw/ data directories are gitignored)
```

### Directory Contract

Every case MUST conform to the canonical structure below. Deviations require a documented
rationale in `tracker/cases.yaml`:

```
cases/{case-id}/
├── spec/           # immutable copies of task specs + input-contract.md
├── data/
│   ├── raw/        # gitignored — data as received
│   ├── interim/    # cleaned, not final
│   └── processed/  # model-ready datasets (parquet)
├── notebooks/      # internal exploration only — never deliverables
├── src/            # modular production code
├── models/         # serialized model artifacts (pkl, joblib) + metrics.json
├── outputs/        # final client deliverables (score files, reports, dashboards)
├── qa/             # gate reports, schema errors, injected_issues.json
└── feedback/       # learning_record.md, session transcripts
```

### Synthetic Data

Synthetic datasets MUST pass the same schema validators (`pandera`) as real client data.
The generators expose three modes:

| Mode | Seed | Purpose |
|------|------|---------|
| demo | 42 | Presentations and handoffs — clean results |
| dev | 99 | Development and edge-case testing |
| stress | 777 | QA gate resilience testing — intentionally degraded data |

No pipeline path exists for synthetic data that bypasses the real validators.

## Quality Gates & Acceptance Criteria

### Gate Thresholds (Non-Overridable Without Governance Approval)

**Gate 3 — Model Performance (minimum):**

| Metric | Threshold |
|--------|-----------|
| AUC-ROC (churn / lead scoring) | ≥ 0.70 |
| Precision @Top20% (churn) | ≥ 0.55 |
| KS Statistic | ≥ 0.25 |
| Brier Score (calibration) | ≤ 0.20 |
| Lift @Decile 1 | ≥ 2.0x |

**Gate 4 — Output Completeness:**

| Check | Threshold |
|-------|-----------|
| Score file customer_id coverage | ≥ 95% of active customers |
| Score file schema compliance | 0 violations |
| Dashboard smoke test | Pass (renders without errors) |

### Task-Level Acceptance Criteria

These criteria are binding and take precedence over any individual task plan:

- **DIAG-001**: 100% of declared data sources assessed; viability decision is binary with justification; zero "TBD" entries.
- **RETEN-001**: AUC ≥ 0.70; score file imports into target ESP without errors; win-back playbook covers ≥ 3 distinct segments.
- **AQUIS-001**: AUC ≥ 0.70; 100% of active CRM leads scored; priority tier assigned to all leads.
- **AQUIS-002**: ≥ 3 acquisition channels analyzed; LTV computed at D30/D90/D180/D365; budget reallocation recommendation includes R$ impact estimate.
- **EXPAN-001**: ≥ 5 named RFM segments; LTV projected at 12 and 24 months with stated methodology; score file imports into target ESP without errors.

## Governance

### Amendment Procedure

1. Amendments MUST be proposed as a written diff to this file with a rationale section.
2. Any change to a Gate 3 or Gate 4 threshold requires explicit documentation of:
   - The business or statistical justification
   - The case(s) affected
   - Whether in-flight cases are grandfathered under the old threshold
3. Principle removals or redefinitions constitute a MAJOR version bump.
4. New principles or materially expanded guidance constitute a MINOR version bump.
5. Clarifications and wording fixes constitute a PATCH version bump.

### Versioning Policy

`MAJOR.MINOR.PATCH` following semantic versioning. The version line below is the
authoritative version of this constitution.

### Compliance Review

- Every `speckit-plan` execution MUST include a Constitution Check section that verifies
  the feature plan does not violate any of the six principles.
- Quality gate bypass decisions MUST be recorded in `qa/` and reviewed at the post-case
  Learning Record session.
- The constitution MUST be reviewed and either confirmed or amended after each completed
  Design Partner case.

---

**Version**: 1.0.0 | **Ratified**: 2026-05-28 | **Last Amended**: 2026-05-28
