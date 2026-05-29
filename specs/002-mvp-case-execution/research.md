# Research: MVP Internal Case Execution Platform

**Branch**: `002-mvp-case-execution` | **Date**: 2026-05-28

All technical decisions are derivable directly from MVP-SPEC-001 §5.3 and the project
constitution. No external research was required — this document records the decisions
and rationale for each architectural choice.

---

## 1. Pipeline Execution Model: Script-Based CLI vs. Workflow Orchestration

**Decision**: Script-based CLI with sequential execution per task, no orchestration framework.

**Rationale**:
- 3 cases × ~5 tasks = ~15 total pipeline executions over 6 weeks. DAG orchestrators
  (Airflow, Prefect) would add infrastructure overhead with no throughput benefit.
- Cairo is the sole operator; there is no parallelism requirement across tasks
  within a single case (DIAG-001 must complete before main tasks start).
- Scripts are directly auditable, git-versioned, and require no server process.
- The QA gate system (`scripts/quality-gate.py`) acts as the execution checkpoint —
  a gate failure halts the pipeline naturally.

**Alternatives considered**:
- Prefect / Luigi: rejected — overkill for 15 sequential task executions over 6 weeks
- Jupyter notebooks as pipeline: rejected — violates P4 (notebooks are process artifacts, not deliverables)
- Makefile: considered as a lightweight runner; deferred to MVP+1 if task chains grow complex

---

## 2. Model Training Approach: Baseline + Production Model

**Decision**: Two-stage model training: `LogisticRegression` (scikit-learn) as baseline
for Gate 3 AUC verification, then `LGBMClassifier` (lightgbm) as the production model
delivered in the score file.

**Rationale**:
- The logistic baseline gives fast (<2 min) AUC verification before investing 10–20 min
  in LightGBM hyperparameter search.
- LightGBM consistently achieves AUC 0.75–0.85 on RFM + engagement feature sets,
  comfortably above the 0.70 gate threshold on the synthetic data profiles.
- Feature importance from LightGBM satisfies the constitution's "top 3 features must
  have business explanation" requirement via `feature_importances_` attribute.

**Alternatives considered**:
- XGBoost: equivalent performance, but LightGBM is faster on tabular data and produces
  slightly better calibration on imbalanced churn targets.
- CatBoost: rejects; adds a heavyweight dependency with marginal gain at this dataset scale.

---

## 3. Report Generation: Markdown → pandoc → PDF

**Decision**: Reports are authored in Markdown and compiled to PDF via `pandoc`.

**Rationale**:
- pandoc is a system dependency (not Python), keeping the Python environment lean.
- Markdown source is git-diffable, readable without a PDF viewer, and templatable.
- The LaTeX back-end produces professional PDFs suitable for client delivery.
- The same Markdown source can be shared directly with clients who prefer plain text.

**Constraint**: pandoc must be installed on Cairo's machine. The `scripts/check-prerequisites.sh`
gate (already in the project) will verify its presence before report generation runs.

---

## 4. Dashboard Format: Self-Contained HTML via Plotly

**Decision**: Dashboards are exported as single self-contained HTML files (`write_html(include_plotlyjs='cdn')` or `full_html=True`), not Looker Studio links.

**Rationale**:
- Self-contained HTML requires zero infrastructure — no Looker Studio account, no shared
  credentials, no expiring links.
- Plotly HTML files open in any browser and can be shared via email or Google Drive
  as attachments — the same delivery channel as PDF reports.
- For clients who specifically request Looker Studio, the HTML can be replaced with a
  Looker Studio link in the delivery package — the contract (Gate 4) only requires that
  "dashboard renders without errors."

**Alternatives considered**:
- Looker Studio: deferred to standard option only if client explicitly requests it.
- Metabase: rejected — requires a running server.

---

## 5. Quality Gate Implementation: Python Assertions + JSON Reports

**Decision**: Each gate is a Python script that runs a series of assertions against
the artifact under review and writes a structured JSON report to `qa/gate{N}_report.json`.
A non-zero exit code signals a blocking failure.

**Rationale**:
- Assertions with explicit thresholds satisfy P5 (computational QA, not manual).
- JSON reports are machine-readable for the tracker's alert logic and human-readable
  for debugging.
- Script-level exit codes integrate naturally with a CI check or shell `&&` chaining
  (`python gate1.py && python train_model.py`).

---

## 6. Schema Validation: pandera DataFrameSchema

**Decision**: Use `pandera.DataFrameSchema` for all input and output DataFrame validation.

**Rationale**:
- pandera schemas are declarative, co-located with the data contract definitions, and
  produce structured error reports compatible with the Gate 1 JSON output format.
- Already established as the project-wide validator (from the synthetic data feature).
- Enables lazy validation (`lazy=True`) to collect all errors in one pass rather than
  stopping at the first violation.

---

## 7. Tracker State Management: YAML + Python Script

**Decision**: `tracker/cases.yaml` is the single source of truth for case and task
state. A Python script (`scripts/update-tracker.py`) reads and writes it. Alert
evaluation runs as a sub-command of the update script.

**Rationale**:
- YAML is human-editable (Cairo can manually correct edge cases), git-diffable, and
  requires no database.
- A dedicated update script prevents manual YAML editing errors from corrupting the
  state machine.
- Alert evaluation co-located with state updates ensures alerts are never stale.

**Alternative considered**: SQLite for case state — rejected because it adds a query
language, a binary file not easily diff-able, and complexity with no benefit at 3-case scale.

---

## 8. Resolved Unknowns

| Unknown | Resolution |
|---------|-----------|
| Business day calculation for deadline alerts | Use Python `businesstimedelta` library or simple weekday check (Mon–Fri); no public holiday calendar at MVP |
| pandoc availability check | Add to `scripts/check-prerequisites.sh` alongside Python version check |
| Score file valid_until calculation | `score_date + 30 calendar days` (not business days) |
| ESP dry-run import test | Validate score file columns match Klaviyo/HubSpot CSV import template; no live API call at MVP |
| Scope change protocol | Documented in Learning Record under "Desvios de prazo"; tracked as a SCOPE_CHANGE state in cases.yaml |
