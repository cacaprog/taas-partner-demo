# Tasks: AQUIS-002 Output Templates

**Input**: Design documents from `specs/006-aquis002-output-template/`

**Prerequisites**: plan.md ✅ | spec.md ✅ | research.md ✅ | data-model.md ✅ | contracts/ ✅

**Tests**: No test tasks generated — not requested in spec. Smoke test included in Polish phase.

**Organization**: Tasks grouped by user story (5 deliverables) with shared infrastructure in Foundational phase.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on other in-flight tasks)
- **[Story]**: User story this task belongs to (US1–US5 from spec.md)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create module stubs and register new builder modules in the package.

- [X] T001 Add `aquis002_models.py`, `aquis002_vertical_config.py`, `aquis002_pdf_utils.py`, `aquis002_pii_checker.py`, `aquis002_cohort_curves.py`, `aquis002_ltv_table.py`, `aquis002_budget_matrix.py`, `aquis002_executive_report.py`, `aquis002_handoff_deck.py` as empty stubs under `shared/generators/builders/` and update `shared/generators/builders/__init__.py` to import each module

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core dataclasses, ICP config, PDF utilities, and PII checker — required by every deliverable builder.

**⚠️ CRITICAL**: No builder (US1–US5) can be completed until this phase is done.

- [X] T002 [P] Implement all dataclasses in `shared/generators/builders/aquis002_models.py`: `EngagementConfig`, `IcpConfig`, `CohortSeries`, `ChannelSummary`, `BudgetMatrixPoint`, `ExceptionFlags`, `DeliverableManifest` — match all fields in `specs/006-aquis002-output-template/data-model.md`
- [X] T003 [P] Implement `shared/generators/builders/aquis002_vertical_config.py`: `get_config(vertical: str) -> IcpConfig` returning fully-populated `IcpConfig` for `"ecommerce"` and `"b2b-saas"` with all benchmark constants, axis labels, exception protocol texts, and `report_template_path` per `specs/006-aquis002-output-template/research.md` Decision 7
- [X] T004 [P] Implement `shared/generators/builders/aquis002_pdf_utils.py`: `compile_pdf(md_path: Path, out_path: Path) -> Path` (pandoc subprocess) and `count_pages(pdf_path: Path) -> int` (pypdf `PdfReader`) — mirror pattern from `shared/generators/builders/diag001_pdf_utils.py`
- [X] T005 [P] Implement `shared/generators/builders/aquis002_pii_checker.py`: `check_pii(output_dir: Path) -> PiiCheckReport` — scan all `.md`, `.xlsx` (cell values via openpyxl), and `.pdf` (text via pypdf) files for email, CPF, and BR phone regex patterns — mirror `shared/generators/builders/diag001_pii_checker.py`

**Checkpoint**: Foundational modules complete — all builders can now be implemented.

---

## Phase 3: User Story 1 — Entregável 1: Cohort Curves (Priority: P1) 🎯 MVP

**Goal**: Given a processed cohort dataset (≥ 3 channels), produce `01_cohort_curves.xlsx` and `01_cohort_curves.pdf` with per-channel retention and revenue curves.

**Independent Test**: Run `aquis002_cohort_curves.build(cohort_series_list, icp_config, output_dir)` against dp-pet-001 interim data; verify XLSX has 3 sheets, charts update when data changes, and PDF renders without error.

- [X] T006 [US1] Implement XLSX generation in `shared/generators/builders/aquis002_cohort_curves.py`: `build_xlsx(cohort_series: list[CohortSeries], config: IcpConfig, out_path: Path) -> Path` — write 3-sheet workbook: (1) `Dados` with one row per channel × month window (retention_m1–m12, revenue_m1–m12), (2) `Retenção` chart sheet showing % retained per channel per window using openpyxl BarChart, (3) `Receita` chart sheet showing cumulative revenue/MRR per channel; channels with `has_sufficient_data=False` get "dados insuficientes" fill color
- [X] T007 [US1] Add PDF generation to `shared/generators/builders/aquis002_cohort_curves.py`: `build_pdf(cohort_series: list[CohortSeries], config: IcpConfig, out_path: Path) -> Path` — render retention and revenue curves as matplotlib PNGs, embed in Markdown, compile via `aquis002_pdf_utils.compile_pdf()`; Y-axis label taken from `config.cohort_metric_label`
- [X] T008 [US1] Add top-level `build(cohort_series, config, output_dir) -> tuple[Path, Path]` function to `shared/generators/builders/aquis002_cohort_curves.py` that calls both `build_xlsx` and `build_pdf` and returns `(xlsx_path, pdf_path)`; raise `InsufficientChannelDataError` if fewer than 3 channels have `has_sufficient_data=True`

**Checkpoint**: `01_cohort_curves.xlsx` and `01_cohort_curves.pdf` independently producible.

---

## Phase 4: User Story 2 — Entregável 2: LTV & Payback Table (Priority: P1)

**Goal**: Given `ChannelSummary` data, produce `02_ltv_payback.xlsx` with conditional formatting and `02_ltv_payback.pdf` with ICP-specific benchmark reference box.

**Independent Test**: Run `aquis002_ltv_table.build(channel_summaries, icp_config, output_dir)` against dp-pet-001 data; verify LTV:CAC formula is auto-calculated, green/yellow/red coloring matches benchmarks, and "n/d" appears for channels missing payback data.

- [X] T009 [US2] Implement XLSX generation in `shared/generators/builders/aquis002_ltv_table.py`: `build_xlsx(summaries: list[ChannelSummary], config: IcpConfig, out_path: Path) -> Path` — write single-sheet workbook with columns: Canal, CAC (R$), LTV 12m (R$), LTV 24m (R$), Payback (meses), LTV:CAC; for SaaS add NRR 12m (%) column; auto-compute LTV:CAC via openpyxl formula `=C2/B2`; apply 3-color conditional formatting on LTV:CAC column using `config.ltv_cac_healthy_ratio` thresholds; cells with `None` display "n/d"
- [X] T010 [US2] Add PDF export to `shared/generators/builders/aquis002_ltv_table.py`: `build_pdf(summaries, config, out_path) -> Path` — render the summary table as Markdown with a pre-formatted benchmark reference box (text from `config.benchmark_box_text`) appended below; compile via `aquis002_pdf_utils.compile_pdf()`
- [X] T011 [US2] Add top-level `build(summaries, config, output_dir) -> tuple[Path, Path]` to `shared/generators/builders/aquis002_ltv_table.py`; derive `ChannelSummary` list from `CohortSeries + EngagementConfig.cac_by_channel` within this function (so callers pass raw data, not pre-computed summaries)

**Checkpoint**: `02_ltv_payback.xlsx` and `02_ltv_payback.pdf` independently producible.

---

## Phase 5: User Story 3 — Entregável 3: Budget Decision Matrix (Priority: P2)

**Goal**: Given channel LTV/NRR and CAC values, produce `03_budget_matrix.pdf` as exactly 1-page A4 landscape with labeled quadrant chart.

**Independent Test**: Run `aquis002_budget_matrix.build(matrix_points, icp_config, output_dir)` with ≥ 3 channels; verify PDF is 1 page A4 landscape, each channel appears in the correct quadrant, and recommendation text matches the quadrant definitions in `data-model.md`.

- [X] T012 [US3] Implement `shared/generators/builders/aquis002_budget_matrix.py`: `build(points: list[BudgetMatrixPoint], config: IcpConfig, output_dir: Path) -> Path` — render a 2×2 quadrant matplotlib figure in A4 landscape (297×210 mm at 150 dpi); X-axis label "CAC (R$)", Y-axis label from `config.matrix_y_axis_label`; draw quadrant divider lines at median X and median Y; place each channel as an annotated scatter point in the correct quadrant; include a legend box with the 4 quadrant recommendation texts; export directly to PDF via `matplotlib.backends.backend_pdf.PdfPages`
- [X] T013 [US3] Add quadrant assignment logic to `shared/generators/builders/aquis002_budget_matrix.py`: `assign_quadrant(point: BudgetMatrixPoint, x_median: float, y_median: float) -> Literal["scale","optimize","review","pause"]`; assign recommendation text to each point from `config`; channels with `x_value=None` or `y_value=None` render as gray unlabeled points with tooltip "dados insuficientes"

**Checkpoint**: `03_budget_matrix.pdf` independently producible as exactly 1 page.

---

## Phase 6: User Story 4 — Entregável 4: Executive Report (Priority: P2)

**Goal**: Given all prior analysis outputs, produce `04_executive_report.pdf` (≤ 15 pages) via Markdown template + pandoc; exception language auto-injected based on `ExceptionFlags`.

**Independent Test**: Run `aquis002_executive_report.build(...)` with E-commerce and SaaS configs; verify PDFs are ≤ 15 pages, LGPD section is present, Protocol 9.1 text appears when `utm_coverage_low=True`, Protocol 9.2 text appears when `all_channels_ltv_below_cac=True`, and no PII appears in either output.

- [X] T014 [P] [US4] Create `shared/templates/aquis002_report_ecomm_template.md`: Markdown template with 8 sections in order — `## Sumário Executivo`, `## Metodologia`, `## Curvas de Cohort` (exhibit placeholder), `## Análise de LTV e Payback` (exhibit placeholder), `## Matriz de Decisão` (exhibit placeholder), `## Recomendações`, `## Limitações e Premissas` (with `{{EXCEPTION_91}}` and `{{EXCEPTION_92}}` placeholder tokens for protocol text injection), `## Declaração LGPD` (pre-written LGPD text); E-commerce metric labels throughout (retention rates, receita acumulada, LTV × CAC quadrant)
- [X] T015 [P] [US4] Create `shared/templates/aquis002_report_saas_template.md`: same structure as the E-commerce template with SaaS-specific metric labels (NRR, GRR, MRR retention, NRR × CAC quadrant) and SaaS benchmark values; `{{EXCEPTION_91}}` token present; `{{EXCEPTION_92}}` text adapted to reference NRR < 100% across all channels
- [X] T016 [US4] Implement `shared/generators/builders/aquis002_executive_report.py`: `build(engagement: EngagementConfig, channel_summaries: list[ChannelSummary], exception_flags: ExceptionFlags, config: IcpConfig, output_dir: Path) -> Path` — read `config.report_template_path`, render Jinja2-style token substitutions (`{{CLIENT_LABEL}}`, `{{ENGAGEMENT_DATE}}`, `{{EXCEPTION_91}}` → `config.exception_91_text` if `flags.utm_coverage_low` else `""`, `{{EXCEPTION_92}}` → `config.exception_92_text` if `flags.all_channels_ltv_below_cac` else `""`), write rendered Markdown to temp file, compile via `aquis002_pdf_utils.compile_pdf()`, call `aquis002_pdf_utils.count_pages()` and log warning if > 15

**Checkpoint**: `04_executive_report.pdf` independently producible with correct exception language and page count.

---

## Phase 7: User Story 5 — Entregável 5: Handoff Session Deck (Priority: P3)

**Goal**: Given client metadata, produce `05_handoff_deck.pptx` with 6 pre-built agenda sections and a `05_handoff_deck.pdf` export.

**Independent Test**: Run `aquis002_handoff_deck.build(engagement, config, output_dir)`; verify PPTX has 6 agenda slides with correct time allocations, client name and date appear via linked fields on all slides, and PDF export renders without error.

- [X] T017 [US5] Implement `shared/generators/builders/aquis002_handoff_deck.py`: `build_pptx(engagement: EngagementConfig, config: IcpConfig, out_path: Path) -> Path` — use python-pptx to create a 16:9 presentation with 6 pre-built sections: (1) Abertura 10 min — cover slide with client label, engagement date, ICP label; (2) Resultados — Curvas de Cohort 15 min — placeholder for cohort curves chart; (3) Resultados — LTV e Payback 15 min — placeholder for LTV table; (4) Matriz de Decisão 10 min — placeholder for budget matrix; (5) Recomendações e Próximos Passos 20 min — 3-bullet placeholder; (6) Q&A 5 min — closing slide; all slides include client label and date in footer via python-pptx footer API
- [X] T018 [US5] Add PDF export to `shared/generators/builders/aquis002_handoff_deck.py`: `build_pdf(pptx_path: Path, out_path: Path) -> Path` — attempt LibreOffice headless conversion (`soffice --headless --convert-to pdf`); on failure, write a single-page PDF placeholder with path to PPTX; mirror graceful-degradation pattern from `shared/generators/builders/diag001_roadmap.py`; add top-level `build(engagement, config, output_dir) -> tuple[Path, Path]` function

**Checkpoint**: `05_handoff_deck.pptx` and `05_handoff_deck.pdf` independently producible.

---

## Phase 8: Polish & Integration

**Purpose**: Wire all builders into the orchestrator, add CLI, and verify the full pipeline runs end-to-end.

- [X] T019 Implement `shared/pipeline/aquis002_deliverables.py`: `run(case_id, vertical, engagement_config=None, strict_page_limit=False) -> DeliverableManifest` — following the contract in `specs/006-aquis002-output-template/contracts/aquis002_deliverables.md`: (1) check precondition parquets exist, raise `MissingInputDataError` if not; (2) load `cohort_by_channel.parquet` and `ltv_channel.parquet`; (3) build `CohortSeries` list and assert ≥ 3 channels with sufficient data; (4) call all five builders in order; (5) compute `ExceptionFlags`; (6) run `aquis002_pii_checker.check_pii(output_dir)`; (7) assert page count for Entregável 4; (8) write `manifest.json` with `DeliverableManifest`; return manifest
- [X] T020 [P] Add `argparse` CLI entry point to `shared/pipeline/aquis002_deliverables.py`: `if __name__ == "__main__"` block accepting `--case-id`, `--vertical`, `--client-label`, `--analyst`, `--utm-coverage` flags; print manifest summary on completion
- [X] T021 [P] Update `shared/generators/builders/__init__.py` to export: `aquis002_cohort_curves`, `aquis002_ltv_table`, `aquis002_budget_matrix`, `aquis002_executive_report`, `aquis002_handoff_deck`, `aquis002_pii_checker`, `aquis002_pdf_utils`, `aquis002_models`, `aquis002_vertical_config`
- [X] T022 Integration smoke test: run `python -m shared.pipeline.aquis002_deliverables --case-id dp-pet-001 --vertical ecommerce --client-label "Petshop Demo"` and verify all 9 files listed in `manifest.files` exist under `cases/dp-pet-001/outputs/aquis002/`, `pii_check == "PASSED"`, and `page_limit_e4_ok == True`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 — **BLOCKS all user story phases**
- **US1 (Phase 3)**: Depends on Phase 2 — no dependency on US2–US5
- **US2 (Phase 4)**: Depends on Phase 2 — no dependency on US1, US3–US5
- **US3 (Phase 5)**: Depends on Phase 2 — no dependency on US1, US2, US4–US5
- **US4 (Phase 6)**: Depends on Phase 2 — no dependency on US1–US3, US5
- **US5 (Phase 7)**: Depends on Phase 2 — no dependency on US1–US4
- **Polish (Phase 8)**: Depends on Phases 3–7 all complete

### User Story Dependencies

- **US1 (P1)**: Independent — start after Phase 2
- **US2 (P1)**: Independent — start after Phase 2; can run in parallel with US1
- **US3 (P2)**: Independent — start after Phase 2; can start once Phase 2 done (does not require US1/US2)
- **US4 (P2)**: Independent — start after Phase 2; can run in parallel with US3
- **US5 (P3)**: Independent — start after Phase 2; does not depend on any deliverable builder

### Within Each User Story

- For US1: T006 (XLSX) → T007 (PDF) → T008 (top-level build + error guard)
- For US2: T009 (XLSX) → T010 (PDF + benchmark box) → T011 (top-level build + data derivation)
- For US3: T012 (chart + PDF) → T013 (quadrant logic)
- For US4: T014 + T015 [parallel] → T016 (report builder, depends on both templates)
- For US5: T017 (PPTX) → T018 (PDF export + top-level build)

### Parallel Opportunities

- **Phase 2**: T002, T003, T004, T005 all in parallel (different files, zero dependencies on each other)
- **Phase 3 + Phase 4**: US1 (T006–T008) and US2 (T009–T011) can run in parallel (different files)
- **Phase 5 + Phase 6**: US3 (T012–T013) and US4 (T014–T016) can run in parallel (different files)
- **Phase 6**: T014 and T015 (two report templates) in parallel
- **Phase 8**: T020 and T021 in parallel (CLI entry and __init__.py update are independent)

---

## Parallel Example: Phase 2

```bash
# All four foundational modules in parallel:
Task: "T002 — aquis002_models.py dataclasses"
Task: "T003 — aquis002_vertical_config.py ICP dispatch"
Task: "T004 — aquis002_pdf_utils.py pandoc + pypdf"
Task: "T005 — aquis002_pii_checker.py PII scan"
```

## Parallel Example: US1 + US2 (both P1)

```bash
# After Phase 2 completes, start both in parallel:
Task: "T006 — aquis002_cohort_curves.py XLSX builder"    # → US1 track
Task: "T009 — aquis002_ltv_table.py XLSX builder"        # → US2 track
```

---

## Implementation Strategy

### MVP First (US1 Only)

1. Phase 1: Setup (T001)
2. Phase 2: Foundational (T002–T005)
3. Phase 3: US1 — Cohort Curves (T006–T008)
4. **STOP and VALIDATE**: `01_cohort_curves.xlsx` and `01_cohort_curves.pdf` correct for dp-pet-001
5. Demo the first deliverable independently

### Incremental Delivery

1. Setup + Foundational → infrastructure ready
2. US1 (T006–T008) → Entregável 1 ready → demo ✅
3. US2 (T009–T011) → Entregável 2 ready → demo ✅
4. US3 (T012–T013) → Entregável 3 ready → demo ✅
5. US4 (T014–T016) → Entregável 4 ready → demo ✅
6. US5 (T017–T018) → Entregável 5 ready → demo ✅
7. Polish (T019–T022) → full pipeline end-to-end

### Parallel Strategy (2 implementers)

After Phase 2 completes:
- Implementer A: US1 → US3 → US5
- Implementer B: US2 → US4 → Polish (T019–T022)

---

## Notes

- `[P]` = different files, no dependency on any in-progress task in the same phase
- `[Story]` label maps to user stories in `specs/006-aquis002-output-template/spec.md`
- Each US phase is independently runnable: the builder module's top-level `build()` function can be called directly without the orchestrator
- Commit after T002–T005 (all green), then after each `build()` top-level function is working
- T022 smoke test confirms the full contract from `specs/006-aquis002-output-template/contracts/aquis002_deliverables.md`
