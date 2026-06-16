# Implementation Plan: DIAG-001 PDF Deliverables Generator

**Branch**: `005-diag001-pdf-deliverables` | **Date**: 2026-06-02 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/005-diag001-pdf-deliverables/spec.md`

---

## Summary

Extend the existing `shared/pipeline/diag001.py` pipeline to generate all five formal DIAG-001 deliverables as client-ready PDF documents (and companion XLSX/PPTX files). The current pipeline generates only a simplified Markdown→PDF report and a `scorecard.json`. The five missing deliverables are: Data Inventory Report (PDF), Data Quality Scorecard (PDF + XLSX), Viability Assessment (embedded in master PDF), Gap Analysis & Remediation Roadmap (PDF + 5-slide PPTX), and Handoff Session Brief (PDF + JSON tracking). The implementation adds a new `shared/pipeline/diag001_deliverables.py` module, a `vertical_config.py` ICP configuration module, five builder classes, five Markdown templates, and updates `requirements.txt` with `openpyxl` and `python-pptx`.

---

## Technical Context

**Language/Version**: Python 3.11+ (per constitution approved stack)

**Primary Dependencies**:
- Existing: `pandas 2.x`, `jinja2 3.x`, `pandera 0.18.x`, `pyyaml 6.x`
- New additions: `openpyxl` (XLSX generation via pandas ExcelWriter), `python-pptx` (slide deck)
- System: `pandoc` + `xelatex` (already used by existing pipeline)

**Storage**: Files — Markdown sources + compiled PDFs + XLSX + PPTX in `cases/{case_id}/outputs/diag001/`; JSON artifacts in `cases/{case_id}/outputs/diag001/` and `cases/{case_id}/qa/`

**Testing**: `pytest` (existing test runner)

**Target Platform**: Linux server (existing deployment environment)

**Project Type**: Pipeline module + CLI wrapper

**Performance Goals**: All 5 deliverables generated within one working session (~minutes, not real-time)

**Constraints**: PDF ≤ 15 pages for Entregável 1; zero PII in any deliverable output; LGPD check must be deterministic

**Scale/Scope**: Per-engagement; up to 3 concurrent Design Partner cases

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Spec-First | ✅ Pass | spec.md and plan.md precede all implementation |
| II. Case Isolation | ✅ Pass | All outputs namespaced under `cases/{case_id}/outputs/diag001/`; no shared mutable state between cases |
| III. Traceability | ✅ Pass | PII check results → `qa/pii_check_report.json`; generation events → `outputs/diag001/scorecard_full.json` |
| IV. Deliverable Separation | ✅ Pass | This feature IS the deliverable generation system; outputs go to `outputs/` with quality contracts |
| V. Computational QA | ✅ Pass | PII check: deterministic regex; LGPD score: numeric (0/60/80/100); scorecard composite: arithmetic formula; all block on failure |
| VI. Structured Feedback | ✅ Pass | Entregável 5 brief structure matches `learning_record_template.md` inputs; handoff session feeds the feedback loop |

**No violations. No complexity justification required.**

---

## Project Structure

### Documentation (this feature)

```text
specs/005-diag001-pdf-deliverables/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── contracts/
│   └── pipeline_interface.md   # Phase 1 output
└── tasks.md             # Phase 2 output (/speckit-tasks — NOT created here)
```

### Source Code

```text
shared/
├── pipeline/
│   ├── diag001.py                      # Existing — minimal changes (add call to new module)
│   └── diag001_deliverables.py         # NEW — main orchestrator for 5 deliverables
│
├── generators/
│   └── builders/
│       ├── diag001_vertical_config.py  # NEW — ICP-specific thresholds + viability rules
│       ├── diag001_pii_checker.py      # NEW — deterministic PII scan (returns pii_check_report.json)
│       ├── diag001_inventory.py        # NEW — Entregável 1: Data Inventory Report builder
│       ├── diag001_scorecard_pdf.py    # NEW — Entregável 2 PDF builder (extends diag_scorecard.py)
│       ├── diag001_scorecard_xlsx.py   # NEW — Entregável 2 XLSX builder
│       ├── diag001_viability.py        # NEW — Entregável 3: Viability Assessment builder
│       ├── diag001_roadmap.py          # NEW — Entregável 4: Gap Analysis + PPTX builder
│       └── diag001_handoff.py          # NEW — Entregável 5: Session Brief + tracking
│
└── templates/
    └── diag001/
        ├── 01_inventory.md.j2          # NEW — Jinja2 template for Entregável 1
        ├── 02_scorecard.md.j2          # NEW — Jinja2 template for Entregável 2
        ├── 03_viability.md.j2          # NEW — Jinja2 template for Entregável 3 (embedded)
        ├── 04_roadmap.md.j2            # NEW — Jinja2 template for Entregável 4
        └── 05_handoff_brief.md.j2      # NEW — Jinja2 template for Entregável 5

cases/{case_id}/
└── src/
    └── run_diag001_deliverables.py     # NEW per case — thin wrapper calling diag001_deliverables.run()

tests/
└── test_diag001_deliverables/
    ├── test_pii_checker.py             # NEW — unit tests for PII detection
    ├── test_vertical_config.py         # NEW — unit tests for ICP rule application
    ├── test_scorecard_composite.py     # NEW — unit tests for composite score formula
    ├── test_viability_rules.py         # NEW — unit tests for automatic viability rules
    └── test_pipeline_integration.py   # NEW — integration test: full pipeline end-to-end with fixtures
```

**requirements.txt additions**:
```
openpyxl>=3.1
python-pptx>=1.0
```

---

## Implementation Phases

### Phase A — Foundation

**A1 — Requirements**
- Add `openpyxl>=3.1` and `python-pptx>=1.0` to `requirements.txt`

**A2 — ICP Configuration Module**
- Create `shared/generators/builders/diag001_vertical_config.py`
- Define `VerticalConfig` dataclass with: healthy-data thresholds per dimension, risk signal definitions, viability matrix defaults per vertical, task list (name + ID) per vertical
- Implement `get_config(vertical: str) -> VerticalConfig` factory
- Unit test: all three verticals return valid configs; unknown vertical raises `ValueError`

**A3 — PII Checker**
- Create `shared/generators/builders/diag001_pii_checker.py`
- Implement `check_pii(data_dir: Path, dpa_confirmed: bool) -> PiiCheckReport`
- Scan column names and 10-row sample values for CPF, email, phone, name patterns
- Return: `{passed: bool, detections: list[PiiDetection], dpa_confirmed: bool}`
- Write report to `qa/pii_check_report.json`
- Unit tests: CPF detected, email detected, clean data passes, DPA flag overrides name-column flag

---

### Phase B — Deliverables 1 & 2

**B1 — Entregável 1: Data Inventory Report**
- Create Jinja2 template `shared/templates/diag001/01_inventory.md.j2`
- Template sections: header, source map table (name / format / rows / months / update frequency), field availability by source (fill rates), ICP-specific fields table, gap/overlap summary
- Create `shared/generators/builders/diag001_inventory.py`
- Implement `build(case_id, config, sources) -> str` → renders Jinja2 template
- Implement PDF compilation via existing `_compile_pdf()` pattern
- Integration test: generates PDF ≤ 15 pages for dp-pet-001 fixture

**B2 — Entregável 2: Scorecard PDF**
- Create Jinja2 template `shared/templates/diag001/02_scorecard.md.j2`
- Template: per-source scorecard table (dimension × score × weight × justification), composite score, engagement-level summary
- Create `shared/generators/builders/diag001_scorecard_pdf.py`
- Implement `build(case_id, config, quality_report, gate1) -> ScorecardResult`
  - Derive all 5 dimensions per source (extending existing `diag_scorecard.py` logic with LGPD dimension)
  - Add LGPD dimension: score derived from `pii_check_report.json` — 100 if clean, 0 if PII+no DPA
  - Compute composite per source and engagement-level composite
  - Block if any justification is empty
- Unit test: composite formula correctness; LGPD score derivation; empty justification blocks generation

**B3 — Entregável 2: Scorecard XLSX**
- Create `shared/generators/builders/diag001_scorecard_xlsx.py`
- Implement `build(scorecard_result: ScorecardResult, output_path: Path) -> Path`
  - Write two sheets: `Scorecard` (raw dimension data), `Resumo` (per-source composite)
  - Use `pandas.ExcelWriter` with `openpyxl` engine
- Unit test: output file is a valid XLSX with two sheets; all expected columns present

---

### Phase C — Deliverables 3 & 4

**C1 — Entregável 3: Viability Assessment**
- Create Jinja2 template `shared/templates/diag001/03_viability.md.j2`
- Template: viability matrix table (task / status emoji+label / unmet pre-conditions / remediation effort)
- Create `shared/generators/builders/diag001_viability.py`
- Implement `build(case_id, config, quality_report) -> ViabilityResult`
  - Apply automatic ICP rules from `vertical_config.py` (FR-006)
  - Add "Consultoria de Estruturação de Dados" recommendation when all tasks are red (FR-005)
  - Minimum 3 tasks evaluated — log warning if fewer are relevant
- Unit tests: E-commerce guest checkout rule; B2B SaaS product usage absence rule; all-red case adds consultoria recommendation

**C2 — Entregável 4: Gap Analysis PDF**
- Create Jinja2 template `shared/templates/diag001/04_roadmap.md.j2`
- Template: prioritized gap list table + 90-day visual timeline (ASCII/text for Markdown compatibility)
- Create `shared/generators/builders/diag001_roadmap.py`
- Implement `build_pdf(case_id, config, viability_result) -> RoadmapResult`
  - Derive gaps from unmet pre-conditions in viability entries
  - Sequence gaps in dependency order (topological sort on `upstream_deps`)
  - Write `roadmap.json`

**C3 — Entregável 4: PPTX Slide Deck**
- Add `build_pptx(roadmap_result: RoadmapResult, output_path: Path) -> Path` to `diag001_roadmap.py`
- Use `python-pptx` to generate 5 slides:
  1. Executive Summary (client label, objective, composite score, overall viability)
  2. Gap List (table: priority / root cause / effort)
  3. Remediation Options (internal vs. external per gap)
  4. 90-Day Roadmap (visual bar/timeline)
  5. Recommended Next Task (task name, viability status, start date estimate)
- Unit test: PPTX has exactly 5 slides; title of each slide matches spec

---

### Phase D — Deliverable 5 & Orchestrator

**D1 — Entregável 5: Handoff Brief**
- Create Jinja2 template `shared/templates/diag001/05_handoff_brief.md.j2`
- Template: four-block 75-minute agenda, deliverable list (with PDF filenames), acceptance criteria reminder, recording note
- Create `shared/generators/builders/diag001_handoff.py`
- Implement `build_brief(case_id, config, manifest) -> Path` — renders and compiles brief PDF
- Implement `record_session(case_id, scheduled_datetime, decisor_confirmed) -> Path` — writes `05_handoff_meta.json`
- Implement `record_recording(case_id, recording_link) -> None` — updates `05_handoff_meta.json` with link
- Implement `check_deadline(case_id) -> bool` — returns True if overdue
- Unit test: deadline flag set correctly; recording link update idempotent

**D2 — Main Orchestrator**
- Create `shared/pipeline/diag001_deliverables.py`
- Implement `run(case_id, vertical, engagement_config) -> DeliverableManifest`:
  1. Load `EngagementConfig` (merge YAML + passed overrides)
  2. Run Gate 1 (reuse existing `run_gate1`)
  3. Run PII check → block if not passed + no DPA
  4. Load quality metrics from `qa/quality_report.json` (run `diag001.run()` first if not present)
  5. Build Entregável 1 (inventory) → compile PDF
  6. Build Entregável 2 (scorecard) → compile PDF + XLSX
  7. Build Entregável 3 (viability) → render as section
  8. Build Entregável 4 (roadmap) → compile PDF + build PPTX
  9. Build Entregável 5 (handoff brief) → compile PDF
  10. Assemble master PDF (concatenate Markdown files → compile)
  11. Write `DeliverableManifest` to `outputs/diag001/manifest.json`
  12. Print summary table of generated files
- Integration test: full pipeline on dp-saas-001 fixture; manifest has all non-None paths; master PDF exists

**D3 — Case-Specific Runner**
- Generate `cases/dp-saas-001/src/run_diag001_deliverables.py` (B2B SaaS case)
- Generate `cases/dp-pet-001/src/run_diag001_deliverables.py` (E-commerce pet case)
- Generate `cases/dp-moda-001/src/run_diag001_deliverables.py` (E-commerce moda case)

---

### Phase E — QA Integration

**E1 — Gate 4 Extension**
- Extend `shared/validators/gate4.py` with `check_diag001_deliverables(case_id)`:
  - Verify all expected output files exist in `outputs/diag001/`
  - Verify `scorecard_full.json` schema (all fields present, composite score in 0–100)
  - Verify `viability.json` has ≥ 3 tasks
  - Verify `pii_check_report.json` shows `passed: true`

**E2 — Handoff Deadline Check**
- Extend `scripts/quality-gate.py` with a call to `check_deadline(case_id)` for any case with `05_handoff_meta.json` present
- Print `[WARN] Recording deadline passed without recording link` if overdue

---

## Complexity Tracking

No constitution violations — table not required.
