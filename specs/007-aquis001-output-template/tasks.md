# Tasks: AQUIS-001 Output Template Pipeline

**Input**: Design documents from `specs/007-aquis001-output-template/`

**Prerequisites**: plan.md ✅ | spec.md ✅ | research.md ✅ | data-model.md ✅ | contracts/ ✅

**Tests**: Pytest validation included in Polish phase (SC-006 requires `pytest` passes for all new modules). No TDD requested.

**Organization**: Tasks grouped by user story. US2 (SHAP export) is placed in Foundational phase because it physically blocks US1 deliverable generation.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on other in-flight tasks)
- **[Story]**: User story this task belongs to (US1–US4 from spec.md)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create module stubs and register new builder modules in the package.

- [X] T001 Add empty stubs for `aquis001_models.py`, `aquis001_vertical_config.py`, `aquis001_pii_checker.py`, `aquis001_score_enricher.py`, `aquis001_feature_analysis.py`, `aquis001_integration_doc.py`, `aquis001_executive_report.py` under `shared/generators/builders/` and update `shared/generators/builders/__init__.py` to import each new module; add empty stub `shared/pipeline/aquis001_deliverables.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core dataclasses, ICP dispatch, PII checker, and SHAP export — required before any deliverable builder can be implemented.

**⚠️ CRITICAL**: No builder (US1–US4) can be completed until this phase is done.

- [X] T002 [P] Implement all dataclasses in `shared/generators/builders/aquis001_models.py`: `EngagementConfig(case_id, icp, analyst, client_label, engagement_date)`, `VerticalConfig(icp, report_template_path, icp_score_columns, auc_threshold, precision_threshold, integration_context, feature_labels, approach_overrides, approach_defaults, avg_deal_value_brl, conversion_delta)`, `ManifestEntry(path, size_bytes, pii_clean, page_count, gate_pass)`, `DeliverableManifest(case_id, icp, generated_at, entries)`, `MissingInputDataError(Exception)` — match all fields in `specs/007-aquis001-output-template/data-model.md`

- [X] T003 [P] Implement `shared/generators/builders/aquis001_vertical_config.py`: `get_config(icp: str) -> VerticalConfig` returning fully-populated `VerticalConfig` for `"saas"` with `auc_threshold=0.72`, `precision_threshold=0.60`, `avg_deal_value_brl=18000`, `conversion_delta=0.15`, full `feature_labels` dict (8 SaaS features → Portuguese labels per `specs/007-aquis001-output-template/research.md` Decision 2), full `approach_overrides` dict (3 override rules) and `approach_defaults` dict (4 tier defaults) per `research.md` Decision 3; E-commerce config returns `VerticalConfig` with `auc_threshold=0.70`, `avg_deal_value_brl=720`, `conversion_delta=0.12`, and E-commerce feature labels (8 features per `research.md` Decision 2); raise `ValueError` for unknown ICP

- [X] T004 [P] Implement `shared/generators/builders/aquis001_pii_checker.py`: `check(file_path: Path, exempt_columns: list[str] | None = None) -> bool` — for CSV files, read each non-exempt column and scan rows for email (`[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}`), CPF (`\d{3}\.\d{3}\.\d{3}-\d{2}`), and phone (`\(\d{2}\)\s?\d{4,5}-\d{4}`) patterns; for `.md` files, scan full text; for `.pdf` files, skip (pandoc output assumed clean); return `True` if no matches found; `exempt_columns` are silently skipped when scanning CSV — for `01_score_file.csv` pass `exempt_columns=["contact_name","company_name","contact_title"]`

- [X] T005 [US2] Modify `shared/pipeline/aquis001.py`: after `model.fit(X_train, y_train)` and before score file generation, add a try/except block that (1) imports `shap`, (2) creates `shap.TreeExplainer(model)` or `shap.LinearExplainer(model, X)` depending on model type, (3) calls `.shap_values(X)` on the full dataset, (4) builds `shap_df = pd.DataFrame(shap_values, columns=num_feature_cols)`, (5) inserts `lead_id` column at position 0 from `features_df["lead_id"].values`, (6) writes to `processed_dir / "aquis001_shap.parquet"` via `shap_df.to_parquet()`; on any exception, print `[AQUIS-001] SHAP computation failed ({e}), skipping shap export` and continue without raising

**Checkpoint**: Foundational modules complete — US1, US3, US4 work can now begin.

---

## Phase 3: User Story 1 — Analyst generates formal SaaS deliverables (Priority: P1) 🎯 MVP

**Goal**: Running `uv run python -m shared.pipeline.aquis001_deliverables --case dp-saas-001 --icp saas` produces all seven output files in `cases/dp-saas-001/outputs/aquis001/` without error.

**Independent Test**: Run the CLI command against dp-saas-001 after ensuring `aquis001.py` has been run; verify `outputs/aquis001/` contains `01_score_file.csv`, `02_feature_analysis.{md,pdf}`, `03_integration_doc.{md,pdf}`, `04_executive_report.{md,pdf}`, and `manifest.json`.

- [X] T006 [US1] Create `shared/templates/aquis001_report_saas_template.md` with 9 sections and `{{PLACEHOLDER}}` substitution markers: (1) header block with `{{CLIENT_LABEL}}`, `{{ENGAGEMENT_DATE}}`, `{{ANALYST}}`; (2) Sumário Executivo explaining what AQUIS-001 delivers for B2B SaaS SDR operations; (3) Performance do Modelo — metrics table with `{{AUC_ROC}}`, `{{PRECISION_TOP20}}`, `{{LIFT_D1}}`, `{{GATE_PASS}}` and pass/fail interpretation; (4) Distribuição de Tiers — `{{TIER_DISTRIBUTION_TABLE}}` with % per tier and SLA per tier; (5) Gap de Conversão — `{{HOT_COUNT}}`, `{{WARM_COUNT}}` and estimated conversion uplift narrative; (6) Impacto em MRR — `{{MRR_IMPACT_ESTIMATE}}` with methodology note ("estimativa baseada em benchmarks do setor"); (7) Próximos Passos — integration steps, re-scoring cadence, IA-003 upsell paragraph; (8) Limitações e Premissas — `{{EXCEPTION_91}}` and `{{EXCEPTION_92}}` blocks; (9) Declaração LGPD — standard LGPD compliance paragraph

- [X] T007 [P] [US1] Implement `shared/generators/builders/aquis001_score_enricher.py`: `build(config: EngagementConfig, vconfig: VerticalConfig, case_root: Path, output_dir: Path) -> Path` — (1) load `{case_root}/outputs/lead_scores.csv`; (2) load `{case_root}/data/processed/aquis001_shap.parquet` (if absent, set all factor columns to tier-based fallback text); (3) merge on `lead_id`; (4) for each lead, sort SHAP feature columns by absolute value descending, take top 3, map each via `vconfig.feature_labels.get(feat, feat)` to produce `top_factor_1/2/3`; (5) derive `recommended_approach` by looking up `(priority_tier, top_raw_feature)` in `vconfig.approach_overrides`, falling back to `vconfig.approach_defaults[priority_tier]`; (6) derive `suggested_sla` from tier lookup: hot→"Contato em até 2 horas", warm→"Contato em até 24 horas", nurture→"Fluxo automatizado", suppress→"Nenhuma ação ativa"; (7) join ICP-specific columns from `{case_root}/data/raw/leads.csv` (company_size, vertical, contact_title for SaaS; referral_flag, trial_completed, days_in_base for ecommerce) if file exists; (8) drop `email` column; (9) write to `output_dir/01_score_file.csv`; return path

- [X] T008 [P] [US1] Implement `shared/generators/builders/aquis001_feature_analysis.py`: `build(config: EngagementConfig, vconfig: VerticalConfig, case_root: Path, output_dir: Path) -> tuple[Path, Path | None]` — (1) load SHAP parquet, compute `mean_abs_shap = shap_df.drop("lead_id",axis=1).abs().mean()`, sort descending, take top 10; (2) map feature names to labels via `vconfig.feature_labels` and assign category (firmográfico / comportamento digital / sinais de urgência / perfil do contato) via a category lookup dict in `vconfig`; (3) load `leads.csv`, filter `converted==1` subset, compute mode of `company_size` and `vertical` (SaaS) or `referral_source` and `device_type` (ecommerce), compute % of converted leads with each top-3 feature active → format as ICP analítico persona paragraph; (4) read `{case_root}/spec/input-contract.md` if present and extract any declared MQL criteria to compare with top model features, else use generic text; (5) render all sections to Markdown, append LGPD declaration; (6) write `output_dir/02_feature_analysis.md`; (7) compile to PDF via `aquis002_pdf_utils.count_pages` / subprocess pandoc call; (8) assert `page_count <= 10`; return `(md_path, pdf_path)`

- [X] T009 [P] [US1] Implement `shared/generators/builders/aquis001_integration_doc.py`: `build(config: EngagementConfig, vconfig: VerticalConfig, output_dir: Path) -> tuple[Path, Path | None]` — render a single-page Markdown doc with 5 sections: (1) score file schema table — all columns from `data-model.md` Output section with type, description, example value, PII-exempt flag; (2) recommended CRM view: filter `action_tier IN ('hot','warm')`, sort `lead_score DESC`, display column list (context label from `vconfig.integration_context`); (3) update cadence: weekly re-scoring, re-run both `aquis001.py` and `aquis001_deliverables.py`; (4) operational vs. analytic use: which columns safe for each, LGPD note; (5) standard LGPD compliance block; write `output_dir/03_integration_doc.md`; compile PDF; assert `page_count == 1`; return `(md_path, pdf_path)`

- [X] T010 [US1] Implement `shared/generators/builders/aquis001_executive_report.py`: `build(config: EngagementConfig, vconfig: VerticalConfig, case_root: Path, output_dir: Path) -> tuple[Path, Path | None, bool]` — (1) load `{case_root}/qa/aquis001_metrics.json`; (2) load `output_dir/01_score_file.csv` (must exist — score enricher runs first); (3) compute `gate_pass = metrics["auc_roc"] >= vconfig.auc_threshold`; (4) compute tier distribution table (count + % per tier); (5) compute `hot_count`, `warm_count`; (6) compute `mrr_impact_estimate = hot_count * vconfig.avg_deal_value_brl * vconfig.conversion_delta` (SaaS) or `revenue_estimate` (ecommerce); (7) render `{{EXCEPTION_91}}` block if `base_converted < 100` (read from metrics or leads.csv count); (8) read ICP template from `vconfig.report_template_path`; (9) substitute all `{{PLACEHOLDER}}` markers; (10) write `output_dir/04_executive_report.md`; (11) compile PDF; (12) assert `page_count <= 10`; return `(md_path, pdf_path, gate_pass)`

- [X] T011 [US1] Implement `shared/pipeline/aquis001_deliverables.py` as CLI orchestrator: `argparse` CLI with `--case`, `--icp`, `--client` (default "Cliente"), `--analyst` (default "Conectivo"), `--date` (default today ISO); pre-flight: assert `cases/{case}/outputs/lead_scores.csv`, `cases/{case}/data/processed/aquis001_shap.parquet`, `cases/{case}/qa/aquis001_metrics.json` exist — raise `MissingInputDataError` with file name if any absent; create `output_dir = cases/{case}/outputs/aquis001/`; build `EngagementConfig`; load `VerticalConfig` via `get_config(icp)`; call builders in order: (1) `score_enricher.build()` → `01_score_file.csv`; (2) `feature_analysis.build()` → `02_*`; (3) `integration_doc.build()` → `03_*`; (4) `executive_report.build()` → `04_*`; (5) run `pii_checker.check()` on each output with appropriate exemptions; (6) build `DeliverableManifest` and write `output_dir/manifest.json`; print summary table of files, sizes, PII status, page counts, gate pass; exit code 0 on success, 1 on `MissingInputDataError`; import `count_pages` from `shared.generators.builders.aquis002_pdf_utils`

- [X] T012 [US1] Run end-to-end validation for dp-saas-001: execute `uv run python -m shared.pipeline.aquis001_deliverables --case dp-saas-001 --icp saas`; verify `cases/dp-saas-001/outputs/aquis001/` contains `01_score_file.csv`, `02_feature_analysis.md`, `02_feature_analysis.pdf`, `03_integration_doc.md`, `03_integration_doc.pdf`, `04_executive_report.md`, `04_executive_report.pdf`, `manifest.json`; verify `01_score_file.csv` has `top_factor_1/2/3`, `recommended_approach`, `suggested_sla` columns with no blank cells; verify `manifest.json` records all files with correct fields

**Checkpoint**: US1 complete — all SaaS deliverables independently produced from dp-saas-001.

---

## Phase 4: User Story 3 — E-commerce ICP variant (Priority: P2)

**Goal**: E-commerce templates and config render correctly — no missing placeholders, correct column set, subscription revenue language.

**Independent Test**: Dry-run `aquis001_deliverables.py` with `--icp ecommerce` against a synthetic ecommerce case or stub inputs; verify `04_executive_report.md` contains "Impacto em Receita de Assinaturas" and `01_score_file.csv` includes `referral_flag` and `trial_completed` columns.

- [X] T013 [P] [US3] Create `shared/templates/aquis001_report_ecomm_template.md`: same 9-section structure as SaaS template but with (6) section titled "Impacto em Receita de Assinaturas" using `{{REVENUE_ESTIMATE}}` (not `{{MRR_IMPACT_ESTIMATE}}`); all SDR/AE references replaced with ESP/CRM workflow language ("responsável pelo clube/assinatura", "sequência no ESP"); tier SLAs adapted for B2C club context; methodology note reads "estimativa baseada em LTV médio de assinante e taxa de conversão observada no mercado"

- [X] T014 [P] [US3] Update `shared/generators/builders/aquis001_vertical_config.py`: complete the E-commerce `VerticalConfig` entry with full `feature_labels` dict (8 E-commerce features per `research.md` Decision 2), `approach_overrides` including `("hot","trial_completed")→"Contato imediato — trial concluído, lead pronto para assinar"` and `("warm","visited_subscription_page")→"ESP: enviar oferta direta do clube — visitou página de assinatura recentemente"`, `approach_defaults` using clube/assinatura language, `icp_score_columns=["referral_flag","trial_completed","days_in_base"]`, `report_template_path` pointing to `aquis001_report_ecomm_template.md`; verify `get_config("ecommerce")` returns without error

- [X] T015 [US3] Dry-run E-commerce template rendering: call `aquis001_executive_report.build()` with a minimal `EngagementConfig(icp="ecommerce")` and stub metrics/score CSV (create in-memory); verify rendered `04_executive_report.md` contains "Impacto em Receita de Assinaturas", `{{REVENUE_ESTIMATE}}` is substituted with a R$ value, no `{{PLACEHOLDER}}` markers remain unresolved; verify `aquis001_score_enricher.build()` adds `referral_flag` and `trial_completed` columns when ICP is ecommerce

**Checkpoint**: E-commerce ICP variant produces correct outputs — ready for future case replication.

---

## Phase 5: User Story 4 — PII compliance verification (Priority: P2)

**Goal**: `manifest.json` records `pii_clean: true` for all generated files in a standard dp-saas-001 run. Score file is clean of email/CPF; PDF outputs are clean of all PII patterns.

**Independent Test**: Inspect `cases/dp-saas-001/outputs/aquis001/manifest.json` after Phase 3 run; every entry must have `pii_clean: true`.

- [X] T016 [US4] Verify PII checker integration in `shared/pipeline/aquis001_deliverables.py`: confirm orchestrator calls `pii_checker.check(path, exempt_columns=["contact_name","company_name","contact_title"])` for `01_score_file.csv` and `pii_checker.check(path)` (no exemptions) for all `.md` files; confirm `manifest.json` `pii_clean` field reflects the result; if any non-exempt file returns `pii_clean: False`, orchestrator prints a WARNING but does not exit with error code (allows analyst to investigate)

- [X] T017 [US4] Add PII edge-case validation: manually insert a synthetic email address (`test@example.com`) into the test leads data for dp-saas-001 and verify that (a) the email is stripped from `01_score_file.csv` by the score enricher (email column dropped per data-model spec), (b) `pii_checker.check("01_score_file.csv", exempt_columns=[...])` returns `True` (email column gone), (c) re-run full pipeline and confirm `manifest.json` shows `pii_clean: true`; restore original data after verification

**Checkpoint**: PII compliance confirmed — all manifest entries clean for dp-saas-001.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Gitignore, pytest, and acceptance criteria validation.

- [X] T018 [P] Update `.gitignore`: add `cases/*/outputs/aquis001/` and `cases/*/data/processed/aquis001_shap.parquet` — mirror the AQUIS-002 gitignore pattern already in place

- [X] T019 Run `uv run pytest` for all new modules: verify `aquis001_models.py`, `aquis001_vertical_config.py`, `aquis001_pii_checker.py`, `aquis001_score_enricher.py`, `aquis001_feature_analysis.py`, `aquis001_integration_doc.py`, `aquis001_executive_report.py`, `aquis001_deliverables.py` are importable without error; run any existing tests and confirm no regressions in pre-existing pipeline modules

- [X] T020 Validate all 7 acceptance criteria from `specs/007-aquis001-output-template/spec.md`: (SC-001) confirm pipeline completes under 60s for dp-saas-001; (SC-002) confirm `01_score_file.csv` has no blank `top_factor_1/2/3` cells; (SC-003) confirm `03_integration_doc.pdf` is exactly 1 page; (SC-004) confirm `02_feature_analysis.pdf` and `04_executive_report.pdf` are ≤ 10 pages; (SC-005) confirm `manifest.json` all `pii_clean: true`; (SC-006) pytest passes; (SC-007) run pipeline twice, confirm output files are byte-identical (determinism check — excluding `generated_at` timestamp in manifest)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Setup — BLOCKS all user story phases
- **US1 (Phase 3)**: Depends on Foundational — especially T005 (SHAP export) and T002/T003 (models + config)
- **US3 (Phase 4)**: Depends on Foundational; can run in parallel with US1 (different files)
- **US4 (Phase 5)**: Depends on US1 (Phase 3) completing T012 end-to-end run
- **Polish (Phase 6)**: Depends on US1 + US3 + US4 complete

### User Story Dependencies

- **US2 (SHAP export — T005)**: Foundational phase, blocks US1 score enricher
- **US1 (Phase 3)**: Starts after Foundational; T007/T008/T009 can run in parallel; T010 needs T006 template; T011 needs T007–T010; T012 needs T011
- **US3 (Phase 4)**: T013/T014 can run in parallel with each other; T015 needs both
- **US4 (Phase 5)**: T016 is a verification of T011; T017 is a data test

### Within Phase 3 (US1)

```
T006 (SaaS template) ──────────────────────────────→ T010 (executive report) ─→ T011 (orchestrator) ─→ T012 (e2e)
T007 (score enricher) ─┐
T008 (feature analysis) ─┼────────────────────────→ T011 (orchestrator) ─→ T012 (e2e)
T009 (integration doc) ─┘
```

### Parallel Opportunities

- T002, T003, T004, T005 in Phase 2 — different files, no mutual dependency (T005 modifies existing file independently)
- T006, T007, T008, T009 in Phase 3 — different files, no mutual dependency
- T013, T014 in Phase 4 — different files
- T018, T019 in Phase 6 — independent

---

## Parallel Example: Phase 3 (US1)

```bash
# These four can launch simultaneously:
Task T006: "Create shared/templates/aquis001_report_saas_template.md"
Task T007: "Implement shared/generators/builders/aquis001_score_enricher.py"
Task T008: "Implement shared/generators/builders/aquis001_feature_analysis.py"
Task T009: "Implement shared/generators/builders/aquis001_integration_doc.py"

# Once T006 is done, T010 can start:
Task T010: "Implement shared/generators/builders/aquis001_executive_report.py"

# Once T007–T010 all done, T011 can start:
Task T011: "Implement shared/pipeline/aquis001_deliverables.py"

# Once T011 done, T012 can start:
Task T012: "Run end-to-end validation for dp-saas-001"
```

---

## Implementation Strategy

### MVP First (US1 + US2 only)

1. Complete Phase 1: Setup (T001)
2. Complete Phase 2: Foundational (T002–T005, especially T005 SHAP export)
3. Complete Phase 3: US1 (T006–T012)
4. **STOP and VALIDATE**: `manifest.json` all present, `01_score_file.csv` has factor columns, PDFs within page limits
5. Demo-ready for dp-saas-001

### Incremental Delivery

1. Setup + Foundational → infrastructure ready
2. US1 (Phase 3) → SaaS deliverables working → demo-ready ✅
3. US3 (Phase 4) → E-commerce templates ready → replicable for dp-pet-001 / dp-moda-001
4. US4 (Phase 5) → PII compliance confirmed → handoff-safe
5. Polish (Phase 6) → pytest passes, acceptance criteria validated

---

## Notes

- `count_pages` is imported from `shared.generators.builders.aquis002_pdf_utils` (do not duplicate)
- `aquis001.py` modification (T005) must not break the existing `run()` function — the SHAP block is a try/except addition only
- `01_score_file.csv` replaces the informal `lead_scores.csv` for client delivery; `lead_scores.csv` remains untouched
- All new outputs go to `outputs/aquis001/` — the existing flat outputs directory is not modified
- If pandoc is unavailable, PDF paths are `None` in manifest; page_count is `null` — this is not a pipeline failure
