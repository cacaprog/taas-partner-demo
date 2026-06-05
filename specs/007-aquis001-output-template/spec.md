# Feature Specification: AQUIS-001 Output Template Pipeline

**Feature Branch**: `007-aquis001-output-template`

**Created**: 2026-06-02

**Status**: Draft

**Input**: Formal deliverables pipeline for AQUIS-001 (Lead Scoring) — both B2B SaaS and E-commerce ICP variants

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 — Analyst generates formal deliverables for a B2B SaaS case (Priority: P1)

An analyst has already run the AQUIS-001 ML pipeline for case dp-saas-001. They now need to produce the four formal client deliverables: enriched score CSV, Feature Analysis PDF, Integration Doc PDF, and Executive Report PDF — ready for client handoff.

**Why this priority**: Core value of the feature; everything else depends on this flow working end-to-end.

**Independent Test**: Running `uv run python -m shared.pipeline.aquis001_deliverables --case dp-saas-001 --icp saas` produces all seven output files in `cases/dp-saas-001/outputs/aquis001/` and exits without error.

**Acceptance Scenarios**:

1. **Given** `aquis001.py` has been run and produced `lead_scores.csv`, `aquis001_shap.parquet`, and `aquis001_metrics.json` for dp-saas-001, **When** the analyst runs `aquis001_deliverables.py --case dp-saas-001 --icp saas`, **Then** seven output files are written to `cases/dp-saas-001/outputs/aquis001/` and `manifest.json` is present.
2. **Given** the above outputs are generated, **When** the analyst opens `01_score_file.csv`, **Then** each lead has `top_factor_1`, `top_factor_2`, `top_factor_3`, `recommended_approach`, and `suggested_sla` populated.
3. **Given** the above outputs are generated, **When** the analyst opens `04_executive_report.pdf`, **Then** it contains model metrics (AUC-ROC, Precision@20%, Lift), tier distribution, and an MRR impact estimate — all without any PII.

---

### User Story 2 — SHAP values are exported by the ML pipeline (Priority: P1)

A data scientist runs the updated `aquis001.py` pipeline for a case. After training the model, SHAP values are automatically computed and saved so the deliverables layer can use them for per-lead factor explanations.

**Why this priority**: Required before any deliverable can produce meaningful top-factor explanations. Blocks Story 1.

**Independent Test**: After running `aquis001.py`, the file `cases/{case-id}/data/processed/aquis001_shap.parquet` exists and contains one row per lead with feature-level SHAP values.

**Acceptance Scenarios**:

1. **Given** a case with `leads.csv` and `product_usage.csv` in `data/raw/`, **When** `aquis001.py` runs successfully, **Then** `aquis001_shap.parquet` is written to `data/processed/` with one row per lead and one column per model feature plus `lead_id`.
2. **Given** the `shap` library is not installed, **When** `aquis001.py` runs, **Then** the pipeline completes normally (score file and metrics still produced), logs a warning about skipped SHAP export, and does not raise an exception.

---

### User Story 3 — E-commerce ICP variant renders correctly (Priority: P2)

An analyst generates deliverables for an E-commerce case (e.g., dp-pet-001 in a future run). The output templates and column sets correctly reflect the E-commerce context (referral_flag, trial_completed, ESP workflow language, subscription revenue estimate).

**Why this priority**: Ensures the ICP dispatch and E-commerce templates are correct before future case replication.

**Independent Test**: Running `aquis001_deliverables.py --case <ecomm-case> --icp ecommerce` produces a `04_executive_report.pdf` that references subscription revenue (not MRR), and `01_score_file.csv` includes `referral_flag` and `trial_completed` columns.

**Acceptance Scenarios**:

1. **Given** an E-commerce case with the required input files, **When** deliverables run with `--icp ecommerce`, **Then** `04_executive_report.pdf` contains "Impacto em Receita de Assinaturas" (not "Impacto em MRR").
2. **Given** the above, **When** `01_score_file.csv` is opened, **Then** it contains `referral_flag` and `trial_completed` columns, and does not contain `contact_title` or `vertical`.

---

### User Story 4 — PII compliance is enforced across all deliverables (Priority: P2)

All PDF and Markdown outputs are free of personal data (email addresses, CPF, phone numbers). The enriched score CSV is exempt for contact_name/company_name (operational data for the SDR) but still checked for email/CPF.

**Why this priority**: LGPD compliance is a hard requirement; clients cannot receive outputs with PII.

**Independent Test**: `manifest.json` records `pii_clean: true` for all generated files after a standard run.

**Acceptance Scenarios**:

1. **Given** the deliverables pipeline has run, **When** `manifest.json` is inspected, **Then** every entry shows `pii_clean: true`.
2. **Given** a score file that contains email addresses in the source data, **When** the enricher runs, **Then** email columns are stripped from `01_score_file.csv` and `manifest.json` records `pii_clean: true` for that file.

---

### Edge Cases

- What happens when `aquis001_shap.parquet` is absent? → `aquis001_deliverables.py` raises `MissingInputDataError` with a clear message directing the analyst to re-run `aquis001.py`.
- What happens when `lead_scores.csv` has zero hot/warm leads? → Tier distribution renders as 0%, MRR impact estimate renders as R$ 0 — no exception raised.
- What happens when `input-contract.md` is absent from the case spec directory? → MQL gap analysis section in Feature Analysis falls back to generic text; no error.
- What happens when pandoc is not installed? → PDF compilation is skipped with a warning; Markdown files are still produced; `manifest.json` records `page_count: null` for those entries.
- What if the model is a LogisticRegression pipeline (LightGBM unavailable)? → SHAP export uses `LinearExplainer`; if that also fails, SHAP export is skipped gracefully.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `aquis001.py` MUST compute SHAP values after model training and save them to `cases/{case-id}/data/processed/aquis001_shap.parquet` (one row per lead, one column per feature, plus `lead_id`).
- **FR-002**: `aquis001.py` MUST complete normally and produce its existing outputs even when SHAP computation fails (graceful degradation with warning log).
- **FR-003**: `aquis001_deliverables.py` MUST accept `--case`, `--icp`, `--client`, `--analyst`, and `--date` CLI arguments.
- **FR-004**: `aquis001_deliverables.py` MUST raise `MissingInputDataError` if any of `lead_scores.csv`, `aquis001_shap.parquet`, or `aquis001_metrics.json` are absent.
- **FR-005**: The score enricher MUST produce `01_score_file.csv` with `top_factor_1`, `top_factor_2`, `top_factor_3`, `recommended_approach`, and `suggested_sla` for every lead, derived from SHAP values.
- **FR-006**: The feature analysis builder MUST produce `02_feature_analysis.pdf` of at most 10 pages, containing top-10 feature importance table, ICP analytical profile, and MQL gap analysis.
- **FR-007**: The integration doc builder MUST produce `03_integration_doc.pdf` of exactly 1 page (A4), containing score file schema, recommended view configuration, update cadence, and LGPD note.
- **FR-008**: The executive report builder MUST produce `04_executive_report.pdf` of at most 10 pages, with model metrics, tier distribution, gap analysis, and ICP-specific revenue impact estimate.
- **FR-009**: The PII checker MUST scan all `.md` and `.pdf` outputs for email, CPF, and phone patterns; `01_score_file.csv` MUST be checked for email/CPF only (contact_name/company_name are exempt).
- **FR-010**: `manifest.json` MUST record `path`, `size_bytes`, `pii_clean`, `page_count` (for PDFs), and `gate_pass` (for executive report) for every generated file.
- **FR-011**: The ICP dispatch (`aquis001_vertical_config.py`) MUST return distinct configurations for `"saas"` and `"ecommerce"`, including separate column sets, acceptance thresholds, and report template paths.
- **FR-012**: Both `aquis001_report_saas_template.md` and `aquis001_report_ecomm_template.md` MUST exist in `shared/templates/` and render without missing placeholder substitution errors.
- **FR-013**: All outputs MUST be written to `cases/{case-id}/outputs/aquis001/`; existing flat outputs in `cases/{case-id}/outputs/` MUST NOT be modified.

### Key Entities

- **EngagementConfig**: case_id, icp variant, analyst name, client label, engagement date — passed through all builders.
- **CohortSeries** (reused concept from AQUIS-002 pattern): in AQUIS-001 context, replaced by **SHAPRow** — lead_id + per-feature SHAP values.
- **DeliverableManifest**: records metadata for all generated files (path, size, PII status, page count, gate status).
- **VerticalConfig**: ICP-specific settings — column set, thresholds, template path, feature label lookup, integration context labels.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All seven output files generated in under 60 seconds for a 1,800-lead case on standard hardware.
- **SC-002**: `01_score_file.csv` has `top_factor_1/2/3` populated for 100% of leads (no blank factor cells).
- **SC-003**: `03_integration_doc.pdf` is exactly 1 page for both ICP variants.
- **SC-004**: `02_feature_analysis.pdf` and `04_executive_report.pdf` are each at most 10 pages for both ICP variants.
- **SC-005**: `manifest.json` records `pii_clean: true` for all files in a standard run with synthetic demo data.
- **SC-006**: `pytest` passes for all new modules with no skipped tests related to this feature.
- **SC-007**: Running the deliverables pipeline twice produces deterministic outputs (same inputs → same outputs, excluding timestamp fields).

---

## Assumptions

- The `shap` library will be added as a project dependency; a `try/except` fallback handles environments where it is unavailable.
- `pandoc` is available in the execution environment (already used by AQUIS-002; no additional setup required).
- ACV (Average Contract Value) for the SaaS MRR estimate and subscription value for the E-commerce revenue estimate are demo-safe constants defined in `aquis001_vertical_config.py`; they are not read from client data.
- `cases/{case-id}/spec/input-contract.md` may or may not exist; the Feature Analysis builder degrades gracefully to generic MQL gap text if absent.
- The existing `cases/{case-id}/outputs/lead_scores.csv` and `AQUIS-001-report.md` remain untouched; this feature adds a new `outputs/aquis001/` subdirectory without replacing anything.
- Primary validation case is dp-saas-001 (B2B SaaS); E-commerce ICP templates and column sets are created but not run end-to-end against a live case in this iteration.
- The pipeline is invoked manually by an analyst, not on a scheduled or automated basis.
