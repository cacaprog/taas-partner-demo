# Research: AQUIS-002 Output Templates

**Branch**: `006-aquis002-output-template` | **Date**: 2026-06-02

---

## Decision 1: Implementation Approach — Programmatic Generators vs. Static File Templates

**Decision**: Programmatic generator modules (Python), not static XLSX/PPTX files filled manually.

**Rationale**: The project already has a fully programmatic DIAG-001 pipeline (`diag001_deliverables.py` + builder modules). Consistency with that pattern produces reproducible, auditable outputs without analyst error risk. The spec assumption "analysts fill templates manually" applies to the conceptual model, not the technical implementation — the generators are the templates, instantiated per case.

**Alternatives considered**:
- Static XLSX workbooks with formulas dropped in `shared/templates/`: rejected — version control of binary files is poor; openpyxl already in requirements.
- Google Sheets / Looker templates: rejected — outside the local pipeline; requires internet connectivity and credentials management.

---

## Decision 2: XLSX Generation — openpyxl

**Decision**: `openpyxl` (already in `requirements.txt`, confirmed used in `diag001_scorecard_xlsx.py`).

**Rationale**: Already present; proven pattern for multi-sheet workbooks with conditional formatting and formula cells. No new dependency required.

**Alternatives considered**: `xlsxwriter` — more expressive chart API but not already in stack; adding a second XLSX library adds maintenance cost.

---

## Decision 3: PDF Generation — pandoc (Markdown → PDF)

**Decision**: Markdown templates compiled via `pandoc`, same as `diag001_pdf_utils.py`. Charts are pre-rendered as PNG by matplotlib and embedded in the Markdown before compilation.

**Rationale**: pandoc is already in the stack per the constitution's Technical Stack section. The `diag001_pdf_utils.py` module already provides `compile_pdf()`. Page count enforcement is added post-compile via `pypdf` (count pages, raise if > 15 for Entregável 4).

**Alternatives considered**: `reportlab` (pure Python PDF) — more control but significantly more complex; rejected.

---

## Decision 4: Presentation Generation — python-pptx

**Decision**: `python-pptx` for Entregável 5 (handoff deck PPTX), identical to the DIAG-001 `diag001_roadmap.py` which already calls `build_pptx()`. PDF export from PPTX uses LibreOffice headless (`soffice --headless --convert-to pdf`) as graceful-degradation path (same as DIAG-001).

**Rationale**: `python-pptx>=1.0` already in `requirements.txt`. Pattern already established.

---

## Decision 5: ICP Variant Dispatch

**Decision**: A `aquis002_vertical_config.py` module (mirroring `diag001_vertical_config.py`) returns an `IcpConfig` object keyed on `vertical` string: `"ecommerce"` → E-commerce config, `"b2b-saas"` → SaaS config. Config carries: axis labels, benchmark thresholds, metric column names, exception protocol text.

**Rationale**: Centralizes all ICP differences in one place. Builder modules call `get_config(vertical)` once and branch only on the config values, never on raw `if vertical == "..."` conditionals scattered across builders.

---

## Decision 6: Input Data Contract (What the Deliverables Pipeline Consumes)

**Decision**: Consume the parquet files already produced by `shared/pipeline/aquis002.py`:
- `cases/{case-id}/data/processed/cohort_by_channel.parquet` — retention rates at D30/D90/D180/D365 per channel
- `cases/{case-id}/data/processed/ltv_channel.parquet` — avg_ltv, total_revenue, n_customers per channel

Additionally, the orchestrator accepts an `EngagementConfig` dict for client label, CAC per channel (entered by analyst), and optional UTM coverage percentage and NRR values (SaaS cases).

**Rationale**: Avoids re-computation. The existing `aquis002.py` already runs before deliverables are generated. The deliverables pipeline is a formatter, not a recomputation engine — consistent with DIAG-001 pattern and the spec's assumption that "complex calculations are performed externally."

**Mapping**: D30→m1, D90→m3, D180→m6, D365→m12 (approximate month windows). This is documented as a declared limitation in Entregável 4's Limitações section.

---

## Decision 7: Benchmark Thresholds

**Decision**: Benchmark values from AQUIS-002 §5 are coded as named constants in `aquis002_vertical_config.py`, not embedded in templates or XLSX cells directly.

E-commerce thresholds:
```python
RETENTION_M3_HEALTHY    = (0.40, 0.60)   # 40–60%
RETENTION_M12_HEALTHY   = (0.20, 0.35)   # 20–35%
LTV_CAC_HEALTHY         = 3.0            # ≥ 3:1
PAYBACK_TYPICAL_MONTHS  = (4, 8)
```

B2B SaaS thresholds:
```python
GRR_HEALTHY     = 0.85       # ≥ 85%
NRR_HEALTHY     = 1.00       # ≥ 100%
NRR_EXCELLENT   = 1.10       # ≥ 110%
LTV_CAC_HEALTHY = 3.0        # ≥ 3:1
PAYBACK_TYPICAL_MONTHS = (12, 18)
CHURN_MONTHLY_ALERT = 0.04   # > 4% is alert
```

---

## Decision 8: Exception Protocol Handling

**Decision**: The orchestrator evaluates two exception conditions before building Entregável 4 and passes the result as flags into `aquis002_executive_report.py`:

- **Flag 9.1** (`utm_coverage_low: bool`): True if `utm_coverage_pct < 0.70`. Triggers insertion of pre-written Protocol 9.1 text in the Limitações section.
- **Flag 9.2** (`all_channels_ltv_below_cac: bool`): True if all channels have LTV:CAC < 1.0. Triggers insertion of Protocol 9.2 text recommending RETEN-001.

**Rationale**: Exception handling is deterministic (no analyst judgment required) and ensures the compliance language is never omitted.

---

## Decision 9: Page Count Enforcement

**Decision**: After pandoc compiles Entregável 4 to PDF, the pipeline checks page count with `pypdf.PdfReader`. If the result exceeds 15 pages, the orchestrator raises `DeliverablePageLimitError` with a message listing which sections to condense. This is a soft check (warning by default, error in strict mode).

**Rationale**: Satisfies FR-008 and SC-004 computationally. The spec acceptance criterion requires ≤ 15 pages; the pipeline must enforce it without relying on analyst self-review.

---

## Decision 10: PII Validation

**Decision**: `aquis002_pii_checker.py` scans all generated text files (`.md`, `.pdf` via text extraction, `.xlsx` cell values) for patterns matching email addresses, CPF numbers, and Brazilian phone numbers before writing the manifest. If any PII is detected, the manifest marks `pii_check: "FAILED"` and the orchestrator logs a warning. PDF text extraction uses `pypdf.PdfReader.pages[n].extract_text()`.

**Rationale**: FR-009 and SC-003 require zero PII in client deliverables. Identical pattern to `diag001_pii_checker.py`.

---

## Resolved Unknowns Summary

| Unknown | Resolution |
|---------|-----------|
| Implementation approach | Programmatic generators (Python), not static files |
| XLSX library | openpyxl (already in stack) |
| PDF library | pandoc + matplotlib (already in stack) |
| PPTX library | python-pptx (already in stack) |
| ICP variant dispatch | `aquis002_vertical_config.py` config object |
| Input data source | Existing `aquis002.py` parquets |
| Benchmark thresholds | Named constants in vertical config |
| Exception protocol triggers | Deterministic flags in orchestrator |
| Page count enforcement | pypdf post-compile check |
| PII validation | Same pattern as `diag001_pii_checker.py` |
