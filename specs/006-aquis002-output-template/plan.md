# Implementation Plan: AQUIS-002 Output Templates

**Branch**: `006-aquis002-output-template` | **Date**: 2026-06-02 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/006-aquis002-output-template/spec.md`

---

## Summary

Build a formal deliverables pipeline for AQUIS-002 (Cohort Analysis por Canal de Aquisição) that generates all five client-ready outputs — cohort curve XLSX/PDF, LTV & payback XLSX/PDF, budget decision matrix PDF, executive report PDF, and handoff deck PPTX/PDF — for both ICP variants (E-commerce and B2B SaaS). The pipeline follows the same builder-module pattern established by `diag001_deliverables.py` and consumes the processed parquet data already produced by `shared/pipeline/aquis002.py`.

---

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: pandas 2.x, openpyxl (XLSX with formulas + conditional formatting), pandoc (Markdown → PDF), matplotlib (chart rendering), python-pptx (PPTX generation)

**Storage**: Parquet (processed cohort data consumed as input), XLSX / PDF / PPTX / Markdown (outputs)

**Testing**: pytest

**Target Platform**: Linux (pipeline execution); desktop productivity tools (analysts consume outputs)

**Project Type**: Pipeline / generator library — same architectural pattern as `shared/pipeline/diag001_deliverables.py`

**Performance Goals**: All five deliverables for one case generated in under 60 seconds

**Constraints**: Entregável 4 PDF ≤ 15 pages; Entregável 3 PDF exactly 1 page A4 landscape; zero PII in any output

**Scale/Scope**: Three Design Partner cases; two ICP variants per case

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-checked after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Spec-First | ✅ PASS | `specs/006-aquis002-output-template/spec.md` exists and is complete |
| II. Case Isolation | ✅ PASS | All outputs written to `cases/{case-id}/outputs/aquis002/`; no cross-case shared mutable state |
| III. Traceability | ✅ PASS | `manifest.json` records all generated files, PII check result, and timestamps |
| IV. Deliverable vs Process | ✅ PASS | Only formal deliverables placed in `outputs/`; intermediate computation stays in `data/processed/` |
| V. Computational QA | ✅ PASS | PII check is deterministic; benchmark thresholds are coded as named constants; page count is asserted post-PDF-compile |
| VI. Structured Feedback Loop | ✅ N/A | This feature adds pipeline infrastructure; learning records are produced at case closure, not here |

No violations. No Complexity Tracking required.

---

## Project Structure

### Documentation (this feature)

```text
specs/006-aquis002-output-template/
├── plan.md              ← this file
├── research.md          ← Phase 0 output
├── data-model.md        ← Phase 1 output
├── contracts/           ← Phase 1 output
│   └── aquis002_deliverables.md
└── tasks.md             ← Phase 2 output (/speckit-tasks — NOT created here)
```

### Source Code

```text
shared/pipeline/
└── aquis002_deliverables.py          # Orchestrator — new file

shared/generators/builders/
├── aquis002_models.py                # Dataclasses — new
├── aquis002_vertical_config.py       # ICP dispatch (ecommerce / saas) — new
├── aquis002_cohort_curves.py         # Entregável 1: XLSX + PDF — new
├── aquis002_ltv_table.py             # Entregável 2: XLSX + PDF — new
├── aquis002_budget_matrix.py         # Entregável 3: 1-page PDF — new
├── aquis002_executive_report.py      # Entregável 4: PDF ≤15 pages — new
├── aquis002_handoff_deck.py          # Entregável 5: PPTX + PDF — new
├── aquis002_pii_checker.py           # PII validation across all outputs — new
└── aquis002_pdf_utils.py             # pandoc compile helpers — new

shared/templates/
├── aquis002_report_ecomm_template.md     # Entregável 4 report (E-commerce) — new
└── aquis002_report_saas_template.md      # Entregável 4 report (B2B SaaS) — new

cases/{case-id}/outputs/aquis002/     # Generated per case (gitignored raw data)
├── 01_cohort_curves.xlsx
├── 01_cohort_curves.pdf
├── 02_ltv_payback.xlsx
├── 02_ltv_payback.pdf
├── 03_budget_matrix.pdf
├── 04_executive_report.pdf
├── 05_handoff_deck.pptx
├── 05_handoff_deck.pdf
└── manifest.json
```

**Structure Decision**: Mirrors the DIAG-001 pattern exactly — one orchestrator in `shared/pipeline/`, one builder module per deliverable type in `shared/generators/builders/`, Markdown templates in `shared/templates/`. This keeps all case-specific output under `cases/{case-id}/` and all reusable logic in `shared/`.

---

## Complexity Tracking

> No constitution violations — section not required.
