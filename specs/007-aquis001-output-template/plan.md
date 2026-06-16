# Implementation Plan: AQUIS-001 Output Template Pipeline

**Branch**: `007-aquis001-output-template` | **Date**: 2026-06-02 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/007-aquis001-output-template/spec.md`

---

## Summary

Build a formal deliverables pipeline for AQUIS-001 (Lead Scoring) that generates all four client-ready file outputs — enriched score CSV (01), Feature Analysis PDF (02), Integration Doc PDF (03), and Executive Report PDF (04) — for both ICP variants (B2B SaaS and E-commerce). The pipeline follows the same builder-module pattern established by `aquis002_deliverables.py`. A small addition to `aquis001.py` exports per-lead SHAP values to parquet, which the deliverables layer uses to derive `top_factor_1/2/3` and `recommended_approach` for every scored lead. Primary validation case: dp-saas-001.

---

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: pandas 2.x, shap (SHAP value export — new dependency, try/except fallback), pandoc (Markdown → PDF), pyarrow (parquet I/O — already in project)

**Storage**: Parquet (SHAP values consumed as input), CSV (enriched score file), Markdown + PDF (report outputs)

**Testing**: pytest

**Target Platform**: Linux (pipeline execution); desktop productivity tools (analysts consume PDF/CSV outputs)

**Project Type**: Pipeline / generator library — same architectural pattern as `shared/pipeline/aquis002_deliverables.py`

**Performance Goals**: All four deliverables for one case generated in under 60 seconds

**Constraints**: Entregável 2 PDF ≤ 10 pages; Entregável 3 PDF exactly 1 page A4; Entregável 4 PDF ≤ 10 pages; zero PII in PDF/MD outputs; `01_score_file.csv` exempt for contact_name/company_name

**Scale/Scope**: Three Design Partner cases; two ICP variants; validated against dp-saas-001 in this iteration

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-checked after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Spec-First | ✅ PASS | `specs/007-aquis001-output-template/spec.md` exists and is complete; design doc in `docs/superpowers/specs/` |
| II. Case Isolation | ✅ PASS | All outputs written to `cases/{case-id}/outputs/aquis001/`; SHAP parquet written to `cases/{case-id}/data/processed/`; no cross-case shared mutable state |
| III. Traceability | ✅ PASS | `manifest.json` records all generated files, PII check result, page counts, and timestamps |
| IV. Deliverable vs Process | ✅ PASS | Only formal deliverables placed in `outputs/aquis001/`; SHAP parquet stays in `data/processed/` as a process artifact |
| V. Computational QA | ✅ PASS | PII check is deterministic regex; acceptance thresholds (AUC) are coded constants in vertical config; page counts asserted post-PDF-compile |
| VI. Structured Feedback Loop | ✅ N/A | This feature adds pipeline infrastructure; learning records produced at case closure, not here |

No violations. No Complexity Tracking required.

---

## Project Structure

### Documentation (this feature)

```text
specs/007-aquis001-output-template/
├── plan.md              ← this file
├── research.md          ← Phase 0 output
├── data-model.md        ← Phase 1 output
├── contracts/           ← Phase 1 output
│   └── aquis001_deliverables.md
└── tasks.md             ← Phase 2 output (/speckit-tasks — NOT created here)
```

### Source Code

```text
shared/pipeline/
├── aquis001.py                           # Modified: add SHAP export after model training
└── aquis001_deliverables.py              # Orchestrator — new file

shared/generators/builders/
├── aquis001_models.py                    # Dataclasses — new
├── aquis001_vertical_config.py           # ICP dispatch (saas / ecommerce) — new
├── aquis001_score_enricher.py            # Entregável 1: enriched CSV — new
├── aquis001_feature_analysis.py          # Entregável 2: Feature Analysis PDF ≤10 pages — new
├── aquis001_integration_doc.py           # Entregável 3: Integration Doc 1-page PDF — new
├── aquis001_executive_report.py          # Entregável 4: Executive Report PDF ≤10 pages — new
└── aquis001_pii_checker.py               # PII validation across all outputs — new

shared/templates/
├── aquis001_report_saas_template.md      # Entregável 4 (B2B SaaS) — new
└── aquis001_report_ecomm_template.md     # Entregável 4 (E-commerce) — new

cases/{case-id}/data/processed/
└── aquis001_shap.parquet                 # Per-lead SHAP values (new output of aquis001.py)

cases/{case-id}/outputs/aquis001/         # Generated per case
├── 01_score_file.csv
├── 02_feature_analysis.md
├── 02_feature_analysis.pdf
├── 03_integration_doc.md
├── 03_integration_doc.pdf
├── 04_executive_report.md
├── 04_executive_report.pdf
└── manifest.json
```

**Structure Decision**: Mirrors AQUIS-002 exactly — one orchestrator in `shared/pipeline/`, one builder module per deliverable in `shared/generators/builders/`, Markdown templates in `shared/templates/`. All case-specific output under `cases/{case-id}/`; all reusable logic in `shared/`.

---

## Complexity Tracking

> No constitution violations — section not required.
