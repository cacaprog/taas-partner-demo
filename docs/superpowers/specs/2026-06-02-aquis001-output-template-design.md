# Design: AQUIS-001 Output Template Pipeline

**Date**: 2026-06-02
**Project**: taas-partner-demo/demo
**Branch**: to be created from master
**Status**: Approved — pending implementation plan

---

## Summary

Build a formal deliverables pipeline for AQUIS-001 (Lead Scoring) that generates all four client-ready file outputs — enriched score CSV, Feature Analysis PDF, Integration Doc PDF, Executive Report PDF — for both ICP variants (B2B SaaS and E-commerce). Follows the exact builder-module pattern established by `aquis002_deliverables.py`. Primary validation case: dp-saas-001 (B2B SaaS).

---

## Context

The existing `shared/pipeline/aquis001.py` trains a LightGBM lead scoring model and produces:
- `cases/{case-id}/outputs/lead_scores.csv` — basic score file (lead_id, score, tier, model_version, score_date)
- `cases/{case-id}/outputs/AQUIS-001-report.md` — thin Markdown report (metrics + tier distribution)
- `cases/{case-id}/outputs/dashboard_sdr.html` — Plotly dashboard

These outputs are informal. The AQUIS-001 spec defines five deliverables; this pipeline produces the four file-based ones. The handoff session (Entregável 5) is a recorded video call, not a file.

---

## Architecture Decision

**Option chosen: full AQUIS-002 mirror** — separate orchestrator + one builder module per deliverable + Markdown templates. Rationale: consistent with the established project pattern; any developer familiar with AQUIS-002 immediately understands AQUIS-001.

---

## File Structure

### Modified
```
shared/pipeline/aquis001.py
  └── addition: compute SHAP values post-training, save to
      cases/{case-id}/data/processed/aquis001_shap.parquet
```

### New: orchestrator
```
shared/pipeline/aquis001_deliverables.py
```

### New: builders
```
shared/generators/builders/
├── aquis001_models.py               # dataclasses: EngagementConfig, DeliverableManifest, SHAPRow
├── aquis001_vertical_config.py      # ICP dispatch: saas | ecommerce
├── aquis001_score_enricher.py       # Entregável 1: enriched CSV
├── aquis001_feature_analysis.py     # Entregável 2: Feature Analysis → PDF ≤10 pages
├── aquis001_integration_doc.py      # Entregável 3: Integration Doc → 1-page PDF
├── aquis001_executive_report.py     # Entregável 4: Executive Report → PDF ≤10 pages
└── aquis001_pii_checker.py          # PII scan across all text outputs
```

### New: Markdown templates
```
shared/templates/
├── aquis001_report_saas_template.md
└── aquis001_report_ecomm_template.md
```

### Generated per case (gitignored raw data)
```
cases/{case-id}/outputs/aquis001/
├── 01_score_file.csv
├── 02_feature_analysis.md
├── 02_feature_analysis.pdf
├── 03_integration_doc.md
├── 03_integration_doc.pdf
├── 04_executive_report.md
├── 04_executive_report.pdf
└── manifest.json
```

---

## Data Flow

```
aquis001.py run
  → cases/{case-id}/data/processed/aquis001_shap.parquet   (new)
  → cases/{case-id}/outputs/lead_scores.csv                (existing)
  → cases/{case-id}/qa/aquis001_metrics.json               (existing)

aquis001_deliverables.py run --case dp-saas-001 --icp saas
  reads: lead_scores.csv + aquis001_shap.parquet + aquis001_metrics.json
  calls: score_enricher → feature_analysis → integration_doc → executive_report
  writes: cases/{case-id}/outputs/aquis001/ + manifest.json
```

---

## Component Specifications

### `aquis001_models.py`

Dataclasses:
- `EngagementConfig`: case_id, icp, analyst, client_label, engagement_date
- `SHAPRow`: lead_id + dict of feature→shap_value
- `DeliverableManifest`: case_id, icp, generated_at, list of ManifestEntry
- `ManifestEntry`: path, size_bytes, pii_clean, page_count (optional), gate_pass (optional)

---

### `aquis001_vertical_config.py`

Returns a config object keyed on `"saas"` or `"ecommerce"`:

| Field | SaaS | E-commerce |
|---|---|---|
| `report_template` | `aquis001_report_saas_template.md` | `aquis001_report_ecomm_template.md` |
| `icp_score_columns` | company_size, vertical, contact_title | referral_flag, trial_completed, days_in_base |
| `auc_threshold` | 0.72 | 0.70 |
| `precision_threshold` | 0.60 | 0.60 |
| `integration_context` | SDR/AE workflow, HubSpot/Salesforce | ESP workflow, Klaviyo/RD Station |
| `feature_labels` | Portuguese label lookup per feature name | Portuguese label lookup per feature name |

---

### `aquis001.py` — SHAP addition

After `model.fit(X_train, y_train)`, add:

```python
# Compute SHAP values for all leads
try:
    import shap
    explainer = shap.TreeExplainer(model)  # or LinearExplainer for LR fallback
    shap_values = explainer.shap_values(X)  # shape: (n_leads, n_features)
    shap_df = pd.DataFrame(shap_values, columns=num_feature_cols)
    shap_df.insert(0, "lead_id", features_df["lead_id"].values)
    shap_df.to_parquet(processed_dir / "aquis001_shap.parquet", index=False)
except Exception as e:
    print(f"[AQUIS-001] SHAP computation failed ({e}), skipping shap export")
```

Fallback: if `shap` unavailable or model is `Pipeline` (LogisticRegression), use permutation importance as a global proxy and write a parquet with uniform values (triggers graceful degradation in enricher).

---

### `aquis001_score_enricher.py` — Entregável 1

**Input**: `lead_scores.csv`, `aquis001_shap.parquet`, `EngagementConfig`, vertical config

**Output**: `outputs/aquis001/01_score_file.csv`

**Logic**:
1. Merge score CSV with SHAP parquet on `lead_id`
2. For each lead: sort features by |SHAP| descending, take top 3, map feature name → Portuguese label via `feature_labels` lookup
3. Derive `recommended_approach` from `action_tier` + `top_factor_1`:
   - hot + demo_requested → `"Contato imediato — lead solicitou demo, prioridade AE"`
   - hot (no demo) → `"Contato em até 2h — múltiplos sinais de intenção"`
   - warm → `"Qualificação SDR + nurture estruturado em 24h"`
   - nurture → `"Sequência automatizada de conteúdo — sem custo de SDR"`
   - suppress → `"Fora do ICP — não alocar tempo de SDR"`
4. Derive `suggested_sla` from action_tier per spec thresholds
5. Add ICP-specific columns (pulled from original `leads.csv` via join if available, else empty)
6. **PII rule**: `contact_name` and `company_name` allowed in this file; email/CPF stripped

---

### `aquis001_feature_analysis.py` — Entregável 2

**Input**: `aquis001_shap.parquet`, `cases/{case-id}/data/raw/leads.csv` (for converted-lead subset), vertical config

**Output**: `outputs/aquis001/02_feature_analysis.md` → `02_feature_analysis.pdf` (≤10 pages)

**Sections**:
1. **Top 10 features**: table with rank, feature label, category (firmográfico / comportamento digital / sinais de urgência / perfil do contato), mean |SHAP| importance
2. **ICP analítico**: profile derived from converted-lead subset — modal company_size, vertical, top 3 active signals; rendered as a persona-style description
3. **Gap MQL**: reads declared MQL criteria from `cases/{case-id}/spec/input-contract.md` (if present) and compares with top model features; falls back to generic text if file absent
4. **LGPD declaration**: standard block (no PII in this deliverable)

Page count asserted ≤10 post-pandoc compile.

---

### `aquis001_integration_doc.py` — Entregável 3

**Input**: vertical config, enriched score file column set

**Output**: `outputs/aquis001/03_integration_doc.md` → `03_integration_doc.pdf` (1 page A4)

**Sections**:
1. **Score file schema**: table of all columns with type, description, example value
2. **Recommended view**: filter `action_tier IN ('hot','warm')`, sort by `lead_score DESC`, display columns list
3. **Update cadence**: weekly re-scoring recommended; re-run `aquis001.py` + `aquis001_deliverables.py`
4. **Operational vs. analytic use**: which columns are safe for each (contact_name/company_name for operational SDR use only)
5. **LGPD compliance note**

Page count asserted exactly 1 post-pandoc compile.

---

### `aquis001_executive_report.py` — Entregável 4

**Input**: `aquis001_metrics.json`, `01_score_file.csv`, ICP template, vertical config, `EngagementConfig`

**Output**: `outputs/aquis001/04_executive_report.md` → `04_executive_report.pdf` (≤10 pages)

**Template substitution placeholders**:

| Placeholder | Source |
|---|---|
| `{{CLIENT_LABEL}}` | EngagementConfig.client_label |
| `{{ENGAGEMENT_DATE}}` | EngagementConfig.engagement_date |
| `{{AUC_ROC}}` | aquis001_metrics.json |
| `{{PRECISION_TOP20}}` | aquis001_metrics.json |
| `{{LIFT_D1}}` | aquis001_metrics.json |
| `{{GATE_PASS}}` | AUC ≥ threshold from vertical config |
| `{{TIER_DISTRIBUTION}}` | computed from 01_score_file.csv |
| `{{HOT_COUNT}}` / `{{WARM_COUNT}}` | computed from 01_score_file.csv |
| `{{MRR_IMPACT_ESTIMATE}}` | SaaS only: hot_count × avg_deal_acv × conversion_delta |
| `{{REVENUE_ESTIMATE}}` | E-commerce only: hot_count × avg_subscription_value × conversion_delta |
| `{{EXCEPTION_91}}` | rendered if base_converted < 100 |
| `{{EXCEPTION_92}}` | rendered if cycle_days > 90 |

ACV and subscription value are constants in `aquis001_vertical_config.py` (demo-safe defaults).

Page count asserted ≤10 post-pandoc compile.

---

### `aquis001_pii_checker.py`

Scans files for:
- Email pattern: `[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}`
- CPF pattern: `\d{3}\.\d{3}\.\d{3}-\d{2}`
- Phone pattern: `\(\d{2}\)\s?\d{4,5}-\d{4}`

`01_score_file.csv` is checked only for email/CPF (contact_name/company_name exempted as operational data).
All `.md` and `.pdf` text extracts checked for all patterns.
Returns `pii_clean: bool` per file for the manifest.

---

### `aquis001_deliverables.py` — Orchestrator

CLI:
```
uv run python -m shared.pipeline.aquis001_deliverables \
  --case dp-saas-001 --icp saas \
  [--client "Empresa X"] [--analyst "Conectivo"] [--date 2026-06-02]
```

Steps:
1. Validate inputs exist (`lead_scores.csv`, `aquis001_shap.parquet`, `aquis001_metrics.json`)
2. Load vertical config
3. Build `EngagementConfig`
4. Create `outputs/aquis001/` directory
5. Call each builder in order; collect file paths
6. Run PII checker on all outputs
7. Write `manifest.json`
8. Print summary (files generated, PII status, gate pass/fail)

Raises `MissingInputDataError` if required files absent (same pattern as AQUIS-002).

---

## Markdown Templates

### `aquis001_report_saas_template.md`

Sections:
1. Header (CLIENT_LABEL, ENGAGEMENT_DATE, ANALYST)
2. Sumário Executivo — what lead scoring delivers for B2B SaaS SDR operations
3. Performance do Modelo — metrics table with GATE_PASS indicator
4. Distribuição de Tiers — table + interpretation (% of base, SLA per tier)
5. Gap de Conversão — current MQL→SQL rate vs. estimated with scoring
6. Impacto em MRR — MRR_IMPACT_ESTIMATE with methodology note
7. Próximos Passos — integration steps, re-scoring cadence, IA-003 upsell mention
8. Limitações e Premissas
9. Declaração LGPD

### `aquis001_report_ecomm_template.md`

Same structure, with:
- Section 6 replaced by: **Impacto em Receita de Assinaturas** (REVENUE_ESTIMATE)
- SDR/AE references replaced by ESP/CRM workflow language
- Tier SLAs adapted for B2C club context

---

## Acceptance Criteria

- [ ] `uv run python -m shared.pipeline.aquis001_deliverables --case dp-saas-001 --icp saas` completes without error
- [ ] All 7 output files generated in `cases/dp-saas-001/outputs/aquis001/`
- [ ] `01_score_file.csv` contains `top_factor_1/2/3`, `recommended_approach`, `suggested_sla`
- [ ] `02_feature_analysis.pdf` ≤ 10 pages
- [ ] `03_integration_doc.pdf` exactly 1 page
- [ ] `04_executive_report.pdf` ≤ 10 pages
- [ ] `manifest.json` records all files with `pii_clean: true`
- [ ] `aquis001_shap.parquet` written to `data/processed/` after `aquis001.py` run
- [ ] Both ICP templates exist and render without missing placeholders
- [ ] `pytest` passes for all new modules

---

## Out of Scope

- Entregável 5 (handoff session) — not a file output
- Running AQUIS-001 for dp-pet-001 or dp-moda-001 — template designed for future replication but not validated here
- Modifying the existing `dashboard_sdr.html` or `lead_scores.csv` in `outputs/` (flat outputs remain untouched; new formal deliverables go to `outputs/aquis001/`)
- SHAP fallback producing per-lead values from permutation importance — if shap library unavailable, top_factor columns will be populated with generic tier-based text rather than feature-specific explanations

---

## Dependencies

- `shap` library (new dependency; `try/except` fallback if absent)
- `pandoc` (already used by AQUIS-002)
- `openpyxl`, `pandas`, `pathlib` (already in project)
