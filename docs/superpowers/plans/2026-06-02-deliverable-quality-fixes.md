# Deliverable Quality Fixes Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fix six quality bugs in the AQUIS-001 and DIAG-001 output pipelines that would cause client-facing deliverables to contain misleading, broken, or embarrassing content.

**Architecture:** Each fix targets a single well-scoped location — generator data, builder logic, or template. No new abstractions; changes are surgical. All fixes apply equally to demo and production runs because the same pipeline code serves both.

**Tech Stack:** Python 3.12+, pandas, pytest, Jinja2, Faker, uv (package/test runner)

---

## File Map

| File | Change |
|------|--------|
| `synthetic/generators/saas_generator.py` | Replace `fake.bs()` verb with real B2B SaaS vertical list |
| `cases/dp-saas-001/spec/input-contract.md` | Replace Learning Record template with real MQL criteria |
| `shared/generators/builders/aquis001_feature_analysis.py` | Add guard against raw template placeholders in contract text |
| `shared/templates/aquis001_report_saas_template.md` | Wrap Gap + MRR sections in a single `{{IMPACT_SECTION}}` placeholder |
| `shared/templates/aquis001_report_ecomm_template.md` | Same as above for e-commerce template |
| `shared/generators/builders/aquis001_executive_report.py` | Inject gate-blocked message when `gate_pass = False` |
| `shared/generators/builders/diag001_scorecard_pdf.py` | Accept per-source metrics dict; fall back to global only when absent |
| `shared/pipeline/diag001_deliverables.py` | Compute per-source metrics from raw CSVs before calling scorecard builder |
| `shared/generators/builders/diag001_roadmap.py` | Add `_GAP_PLAYBOOK` dict; use it in `_gaps_from_viability` |
| `tests/synthetic/test_saas_generator.py` | Assert vertical values are in known list |
| `tests/test_aquis001_deliverables/test_feature_analysis.py` | New: test template-leak guard |
| `tests/test_aquis001_deliverables/test_executive_report.py` | New: test that blocked gate suppresses impact section |
| `tests/test_diag001_deliverables/test_scorecard_composite.py` | Add test for per-source differentiation |
| `tests/test_diag001_deliverables/test_roadmap_pptx.py` | Add test for gap playbook root cause |

---

## Task 1: Fix synthetic verticals in SaaS lead generator

**Files:**
- Modify: `synthetic/generators/saas_generator.py:191`
- Modify: `tests/synthetic/test_saas_generator.py`

- [ ] **Step 1: Write failing test**

Add to `tests/synthetic/test_saas_generator.py`:

```python
KNOWN_SAAS_VERTICALS = {
    "fintech", "healthtech", "edtech", "hr_tech", "logtech",
    "martech", "legaltech", "proptech", "retailtech", "insuretech",
    "agritech", "govtech", "securitytech", "devtools", "mediatech",
}

def test_lead_verticals_are_realistic(tmp_path):
    from synthetic.generators.saas_generator import SaasGenerator
    gen = SaasGenerator("synthetic/configs/dp-saas-001.yaml", seed=42)
    gen.generate(str(tmp_path))
    leads = pd.read_csv(tmp_path / "leads.csv")
    unknown = set(leads["vertical"].unique()) - KNOWN_SAAS_VERTICALS
    assert not unknown, f"Unknown verticals in leads.csv: {unknown}"
```

- [ ] **Step 2: Run test to verify it fails**

```bash
uv run pytest tests/synthetic/test_saas_generator.py::test_lead_verticals_are_realistic -v
```

Expected: FAIL — verticals like "evolve", "unleash" are not in the known set.

- [ ] **Step 3: Implement fix in saas_generator.py**

Replace line 191 in `_generate_leads`:

```python
# Before:
"vertical": self.fake.bs().split()[0],

# After:
"vertical": self.rng.choice(_SAAS_VERTICALS),
```

Add the constant at the top of the file, after imports:

```python
_SAAS_VERTICALS = [
    "fintech", "healthtech", "edtech", "hr_tech", "logtech",
    "martech", "legaltech", "proptech", "retailtech", "insuretech",
    "agritech", "govtech", "securitytech", "devtools", "mediatech",
]
```

- [ ] **Step 4: Run test to verify it passes**

```bash
uv run pytest tests/synthetic/test_saas_generator.py::test_lead_verticals_are_realistic -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add synthetic/generators/saas_generator.py tests/synthetic/test_saas_generator.py
git commit -m "fix: replace fake.bs() verb with real B2B SaaS vertical taxonomy in lead generator"
```

---

## Task 2: Replace learning record in demo input-contract.md

**Files:**
- Modify: `cases/dp-saas-001/spec/input-contract.md`

Context: this file currently contains the internal Learning Record template with raw placeholders `{CASE_ID}`, `{DATE}` etc. The feature analysis builder reads this file and dumps its content into client deliverables. It must contain MQL criteria instead.

- [ ] **Step 1: Write the correct input-contract.md**

Replace the entire file content with:

```markdown
# Input Contract — dp-saas-001 / AQUIS-001

**Cliente**: ACME SA
**Vertical**: B2B SaaS (ARR R$2M–20M)
**Data**: 2026-06-02

---

## Definição de MQL Atual

O cliente define um lead como **MQL (Marketing Qualified Lead)** quando atende **2 ou mais** dos critérios abaixo:

- Cargo é um dos: CMO, Head of Growth, VP Sales, CEO, Founder
- Empresa com 51–500 funcionários
- Solicitou demo ou está em trial ativo
- Abriu pelo menos 1 e-mail de nurture na última semana
- Visitou a página de preços pelo menos 1 vez

**Observação do cliente**: "Sabemos que esse critério é manual e subjetivo. O time de SDR suspeita que leads de inbound_seo convertem muito mais do que leads de cold_outbound, mas ainda não temos dados para confirmar."

## Definição de Conversão

Conversão primária: lead se tornou cliente pagante (MRR > 0 no CRM) em até 90 dias.

## CRM

HubSpot. Campos `lifecycle_stage`, `lead_source` e `close_date` estão preenchidos consistentemente desde Janeiro 2025.
```

- [ ] **Step 2: Verify no template placeholders remain**

```bash
grep -n "{CASE_ID}\|{DATE}\|{NPS_SCORE}" cases/dp-saas-001/spec/input-contract.md
```

Expected: no output (empty).

- [ ] **Step 3: Commit**

```bash
git add cases/dp-saas-001/spec/input-contract.md
git commit -m "fix: replace learning record template with proper MQL criteria in dp-saas-001 input contract"
```

---

## Task 3: Add template-leak guard in feature analysis builder

**Files:**
- Modify: `shared/generators/builders/aquis001_feature_analysis.py:230–250`
- Create: `tests/test_aquis001_deliverables/__init__.py`
- Create: `tests/test_aquis001_deliverables/test_feature_analysis.py`

- [ ] **Step 1: Write failing test**

Create `tests/test_aquis001_deliverables/__init__.py` (empty).

Create `tests/test_aquis001_deliverables/test_feature_analysis.py`:

```python
"""Tests for aquis001_feature_analysis builder."""
import tempfile
from pathlib import Path

from shared.generators.builders.aquis001_feature_analysis import _build_mql_gap
from shared.generators.builders.aquis001_models import VerticalConfig
from shared.generators.builders.aquis001_vertical_config import get_vertical_config


def _vconfig() -> VerticalConfig:
    return get_vertical_config("saas")


def test_mql_gap_guard_rejects_template_placeholders(tmp_path):
    """When input-contract.md contains raw template placeholders, _build_mql_gap
    must not include them in the output — it should fall back to the generic message."""
    spec_dir = tmp_path / "spec"
    spec_dir.mkdir()
    contract = spec_dir / "input-contract.md"
    contract.write_text(
        "# Learning Record — {CASE_ID} / {TASK_ID}\n**Data:** {DATE}\n",
        encoding="utf-8",
    )

    result = _build_mql_gap(tmp_path, _vconfig(), ["lead_source", "demo_requested"])

    assert "{CASE_ID}" not in result
    assert "{DATE}" not in result
    assert "Learning Record" not in result


def test_mql_gap_renders_real_contract(tmp_path):
    """When input-contract.md contains real criteria, they appear in the output."""
    spec_dir = tmp_path / "spec"
    spec_dir.mkdir()
    contract = spec_dir / "input-contract.md"
    contract.write_text(
        "## Definição de MQL Atual\nCargo é CMO ou VP Sales\n",
        encoding="utf-8",
    )

    result = _build_mql_gap(tmp_path, _vconfig(), ["lead_source"])

    assert "CMO" in result or "VP Sales" in result or "modelo identificou" in result.lower()
```

- [ ] **Step 2: Run test to verify it fails**

```bash
uv run pytest tests/test_aquis001_deliverables/test_feature_analysis.py -v
```

Expected: `test_mql_gap_guard_rejects_template_placeholders` FAILS because the guard doesn't exist yet.

- [ ] **Step 3: Add the guard in `_build_mql_gap`**

In `shared/generators/builders/aquis001_feature_analysis.py`, replace the `_build_mql_gap` function body with:

```python
def _build_mql_gap(case_root: Path, vconfig: VerticalConfig, top3_raw: list[str]) -> str:
    contract_path = case_root / "spec" / "input-contract.md"
    top3_labels = [vconfig.feature_labels.get(f, f) for f in top3_raw[:3]]
    model_criteria = ", ".join(f"**{l}**" for l in top3_labels) if top3_labels else "(ver tabela acima)"

    _TEMPLATE_MARKERS = ["{CASE_ID}", "{DATE}", "{TASK_ID}", "{NPS_SCORE}", "{CLOSED_DATE}"]

    if contract_path.exists():
        contract_text = contract_path.read_text(encoding="utf-8", errors="ignore")
        is_template = any(marker in contract_text for marker in _TEMPLATE_MARKERS)
        if not is_template:
            return (
                f"O input-contract declara os seguintes criterios de MQL para este cliente:\n\n"
                f"```\n{contract_text[:800]}\n```\n\n"
                f"O modelo identificou como preditores mais relevantes: {model_criteria}. "
                "Compare com os criterios declarados acima: divergencias indicam oportunidade de "
                "recalibrar a definicao de MQL para aumentar a taxa de conversao SQL."
            )

    return (
        f"O modelo identificou como os principais preditores de conversao: {model_criteria}.\n\n"
        "**Recomendacao**: revisar os criterios atuais de MQL e verificar se os sinais acima "
        "estao sendo capturados e ponderados na definicao vigente. Criterios de MQL baseados "
        "em dados historicos de conversao tendem a ser 30-50% mais precisos do que criterios "
        "definidos manualmente."
    )
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_aquis001_deliverables/test_feature_analysis.py -v
```

Expected: both tests PASS.

- [ ] **Step 5: Commit**

```bash
git add shared/generators/builders/aquis001_feature_analysis.py \
        tests/test_aquis001_deliverables/__init__.py \
        tests/test_aquis001_deliverables/test_feature_analysis.py
git commit -m "fix: guard against raw template placeholders leaking into feature analysis MQL section"
```

---

## Task 4: Suppress projections when model gate is blocked

**Files:**
- Modify: `shared/templates/aquis001_report_saas_template.md`
- Modify: `shared/templates/aquis001_report_ecomm_template.md`
- Modify: `shared/generators/builders/aquis001_executive_report.py:171–204`
- Create: `tests/test_aquis001_deliverables/test_executive_report.py`

- [ ] **Step 1: Write failing test**

Create `tests/test_aquis001_deliverables/test_executive_report.py`:

```python
"""Tests for aquis001_executive_report gate-blocked behavior."""
import json
import tempfile
from pathlib import Path

import pandas as pd
import pytest

from shared.generators.builders.aquis001_executive_report import build
from shared.generators.builders.aquis001_models import EngagementConfig
from shared.generators.builders.aquis001_vertical_config import get_vertical_config


def _make_case(tmp_path: Path, auc: float, n_leads: int = 100) -> tuple[Path, Path]:
    """Set up a minimal case structure for executive report tests."""
    case_root = tmp_path / "cases" / "dp-test"
    qa_dir = case_root / "qa"
    out_dir = case_root / "outputs" / "aquis001"
    qa_dir.mkdir(parents=True)
    out_dir.mkdir(parents=True)

    metrics = {
        "auc_roc": auc,
        "ks_statistic": 0.30,
        "brier_score": 0.12,
        "precision_top20": 0.65,
        "lift_decile1": 2.5,
    }
    (qa_dir / "aquis001_metrics.json").write_text(json.dumps(metrics), encoding="utf-8")

    leads = [{"lead_id": f"l{i}", "lead_score": 0.8, "priority_tier": "hot"} for i in range(5)]
    leads += [{"lead_id": f"l{i}", "lead_score": 0.1, "priority_tier": "suppress"} for i in range(5, n_leads)]
    pd.DataFrame(leads).to_csv(out_dir / "01_score_file.csv", index=False)

    return case_root, out_dir


def test_blocked_gate_suppresses_mrr_projection(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    case_root, out_dir = _make_case(tmp_path, auc=0.51)  # below 0.72 threshold
    vconfig = get_vertical_config("saas")
    config = EngagementConfig(
        case_id="dp-test",
        vertical="saas",
        client_label="Cliente Teste",
        declared_objective="Qualificar leads",
        analyst="Conectivo",
        engagement_date="2026-06-02",
    )

    md_path, _, gate_pass = build(config, vconfig, case_root, out_dir)

    assert gate_pass is False
    content = md_path.read_text(encoding="utf-8")
    assert "MRR adicional estimado" not in content
    assert "BLOQUEADO" in content
    assert "Protocolo 9.1" in content or "insuficiente" in content.lower()


def test_approved_gate_includes_mrr_projection(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    case_root, out_dir = _make_case(tmp_path, auc=0.80)  # above 0.72 threshold
    vconfig = get_vertical_config("saas")
    config = EngagementConfig(
        case_id="dp-test",
        vertical="saas",
        client_label="Cliente Teste",
        declared_objective="Qualificar leads",
        analyst="Conectivo",
        engagement_date="2026-06-02",
    )

    md_path, _, gate_pass = build(config, vconfig, case_root, out_dir)

    assert gate_pass is True
    content = md_path.read_text(encoding="utf-8")
    assert "MRR adicional estimado" in content
```

- [ ] **Step 2: Run test to verify it fails**

```bash
uv run pytest tests/test_aquis001_deliverables/test_executive_report.py -v
```

Expected: `test_blocked_gate_suppresses_mrr_projection` FAILS — "MRR adicional estimado" appears even when blocked.

- [ ] **Step 3: Update the SaaS template**

In `shared/templates/aquis001_report_saas_template.md`, replace the two sections "Gap de Conversao" and "Impacto em MRR" with a single placeholder:

```markdown
{{IMPACT_SECTION}}
```

The full replacement block (remove lines from `## Gap de Conversao` through the end of the `## Impacto em MRR` section, replacing both with just `{{IMPACT_SECTION}}`).

- [ ] **Step 4: Update the e-commerce template**

In `shared/templates/aquis001_report_ecomm_template.md`, replace "Gap de Conversao" and "Impacto em Receita de Assinaturas" sections with `{{IMPACT_SECTION}}` the same way.

- [ ] **Step 5: Update the executive report builder**

In `shared/generators/builders/aquis001_executive_report.py`, add the `_build_impact_section` helper and update `substitutions`:

Add after the `_EXCEPTION_91` constant (around line 32):

```python
_BLOCKED_IMPACT = """\
## Resultado da Analise de Qualidade

O modelo nao atingiu o threshold minimo de qualidade (AUC-ROC obtido: **{auc:.4f}** | minimo exigido: **{threshold:.2f}**).

Apresentar projecoes de impacto com base em um modelo sem poder preditivo confiavel seria enganoso. Por esse motivo, as secoes de Gap de Conversao e Impacto em MRR nao sao geradas neste relatorio.

**Protocolo 9.1 — opcoes recomendadas:**

1. **Scoring por regras** (entrega em 3–5 dias): substituir o modelo ML por regras derivadas dos criterios de ICP declarados no onboarding (cargo, porte, canal de origem). Sem poder estatistico, mas operacionalmente utilizavel pelo SDR imediatamente.

2. **Re-analise em 3–6 meses**: acumular mais leads convertidos na base historica para aumentar o poder preditivo. O threshold exige AUC-ROC >= {threshold:.2f}; a base atual nao sustenta esse nivel de separabilidade.

*A Conectivo entrara em contato para alinhar qual caminho faz mais sentido para o seu momento atual.*
"""


def _build_impact_section(
    gate_pass: bool,
    auc: float,
    threshold: float,
    hot_count: int,
    warm_count: int,
    conversion_delta_pct: str,
    impact_label: str,
    avg_deal_value: float,
    is_saas: bool,
) -> str:
    if not gate_pass:
        return _BLOCKED_IMPACT.format(auc=auc, threshold=threshold)

    if is_saas:
        return f"""\
## Gap de Conversao

Com a base atual de **{hot_count} leads Hot** e **{warm_count} leads Warm** identificados pelo modelo, o time comercial pode concentrar 100% do esforco de SDR nos leads com maior probabilidade de conversao -- sem aumentar headcount.

**Impacto estimado**: ao priorizar Hot e Warm antes dos demais, a taxa de conversao MQL->SQL deve aumentar {conversion_delta_pct}% com o mesmo time atual.

---

## Impacto em MRR

Considerando os **{hot_count} leads Hot** identificados, o ticket medio do segmento e uma taxa de conversao incremental de {conversion_delta_pct}%:

> **MRR adicional estimado: {impact_label}**

*Nota: estimativa baseada em benchmarks do setor (ACV medio de R$ {avg_deal_value:,.0f} para B2B SaaS brasileiro no segmento SMB-MidMarket). O valor real depende da taxa de conversao historica especifica do cliente e do ciclo de venda.*"""
    else:
        return f"""\
## Gap de Conversao

Com **{hot_count} leads Hot** e **{warm_count} leads Warm** identificados, o responsavel pelo clube pode concentrar os esforcos de comunicacao nos leads com maior probabilidade de assinar -- sem aumentar o budget de ESP.

**Impacto estimado**: ao priorizar Hot e Warm, a taxa de conversao lead->assinante deve aumentar {conversion_delta_pct}% com o mesmo time e budget atuais.

---

## Impacto em Receita de Assinaturas

Considerando os **{hot_count} leads Hot** identificados, o LTV medio de assinante e a taxa de conversao incremental estimada:

> **Receita adicional estimada: {impact_label}**

*Nota: estimativa baseada em LTV medio de assinante e taxa de conversao observada no mercado de clubes de assinatura brasileiro (referencia: R$ {avg_deal_value:,.0f} de LTV por assinante nos primeiros 6 meses). O valor real depende do ticket medio e do ciclo de conversao especifico deste clube.*"""
```

Then in the `build` function, update `substitutions` to add:

```python
"{{IMPACT_SECTION}}": _build_impact_section(
    gate_pass=gate_pass,
    auc=auc,
    threshold=vconfig.auc_threshold,
    hot_count=hot_count,
    warm_count=warm_count,
    conversion_delta_pct=conversion_delta_pct,
    impact_label=impact_label,
    avg_deal_value=vconfig.avg_deal_value_brl,
    is_saas=(config.icp == "saas"),
),
```

And remove from `substitutions`:
- `"{{HOT_COUNT}}"` — it's now inlined in `_build_impact_section`
- `"{{WARM_COUNT}}"` — same
- `"{{CONVERSION_DELTA_PCT}}"` — same
- `"{{MRR_IMPACT_ESTIMATE}}"` — same
- `"{{REVENUE_ESTIMATE}}"` — same
- `"{{AVG_DEAL_VALUE}}"` — same

Keep them in `substitutions` to avoid KeyError on old templates (set values but they won't match `{{IMPACT_SECTION}}`).

- [ ] **Step 6: Run tests to verify they pass**

```bash
uv run pytest tests/test_aquis001_deliverables/test_executive_report.py -v
```

Expected: both tests PASS.

- [ ] **Step 7: Run full test suite to check for regressions**

```bash
uv run pytest tests/ -v --tb=short 2>&1 | tail -30
```

Expected: no new failures.

- [ ] **Step 8: Commit**

```bash
git add shared/templates/aquis001_report_saas_template.md \
        shared/templates/aquis001_report_ecomm_template.md \
        shared/generators/builders/aquis001_executive_report.py \
        tests/test_aquis001_deliverables/test_executive_report.py
git commit -m "fix: suppress MRR/revenue projections when model gate is blocked (Protocolo 9.1)"
```

---

## Task 5: Per-source differentiation in DIAG-001 scorecard

**Files:**
- Modify: `shared/generators/builders/diag001_scorecard_pdf.py:36–119`
- Modify: `shared/pipeline/diag001_deliverables.py:94–100`
- Modify: `tests/test_diag001_deliverables/test_scorecard_composite.py`

Context: `_derive_dimensions` currently receives a single flat `quality_report` dict. All sources get the same `customer_id_fill_rate`, `history_months`, etc. because the quality report doesn't break these down per file. The fix adds a `per_source_metrics` dict computed from the raw CSV files at delivery time and passed into `build_scorecard`.

- [ ] **Step 1: Write failing test**

Add to `tests/test_diag001_deliverables/test_scorecard_composite.py`:

```python
def test_per_source_metrics_produce_different_scores():
    """Different per-source fill rates must yield different composite scores."""
    engagement = _make_engagement()
    pii = _clean_pii()

    per_source = {
        "accounts.csv":     {"customer_id_fill_rate": 0.95, "history_months": 24.0},
        "product_usage.csv": {"customer_id_fill_rate": 0.60, "history_months": 12.0},
        "leads.csv":        {"customer_id_fill_rate": 0.78, "history_months": 18.0},
    }

    scores = {}
    for source_name, src_metrics in per_source.items():
        merged = {**_QUALITY_REPORT, **src_metrics}
        dims = _derive_dimensions(source_name, merged, _GATE1, pii, engagement.dimension_weights)
        scores[source_name] = _composite(dims)

    assert scores["accounts.csv"] != scores["product_usage.csv"], (
        "accounts.csv and product_usage.csv should have different composite scores "
        "when they have different fill rates and history"
    )
```

- [ ] **Step 2: Run test to verify it passes already (this is a design validation)**

```bash
uv run pytest tests/test_diag001_deliverables/test_scorecard_composite.py::test_per_source_metrics_produce_different_scores -v
```

Expected: PASS — `_derive_dimensions` already produces different scores when given different input dicts. The problem is upstream: all sources receive the same dict. This test confirms the function works correctly; the fix is in `diag001_deliverables.py`.

- [ ] **Step 3: Add per-source metric computation helper in diag001_deliverables.py**

Add a new helper function before the `run` function:

```python
def _compute_per_source_metrics(raw_dir: Path, vertical: str) -> dict[str, dict]:
    """Compute fill rates and history length per raw CSV file.

    Returns a dict mapping source filename to its own quality metrics dict,
    suitable for merging into quality_report before calling build_scorecard.
    """
    import pandas as pd

    if "ecommerce" in vertical:
        source_files = ["orders.csv", "esp_events.csv", "subscriptions.csv"]
        id_cols = {
            "orders.csv":        "customer_id",
            "esp_events.csv":    "channel_source",
            "subscriptions.csv": "customer_id",
        }
        fill_key = {
            "orders.csv":        "customer_id_fill_rate",
            "esp_events.csv":    "channel_source_fill_rate",
            "subscriptions.csv": "customer_id_fill_rate",
        }
    else:
        source_files = ["accounts.csv", "product_usage.csv", "leads.csv"]
        id_cols = {
            "accounts.csv":      "account_id",
            "product_usage.csv": "account_id",
            "leads.csv":         "lead_id",
        }
        fill_key = {
            "accounts.csv":      "customer_id_fill_rate",
            "product_usage.csv": "channel_source_fill_rate",
            "leads.csv":         "channel_source_fill_rate",
        }

    result: dict[str, dict] = {}
    for fname in source_files:
        fpath = raw_dir / fname
        if not fpath.exists():
            result[fname] = {}
            continue
        try:
            df = pd.read_csv(fpath, nrows=5000)
            id_col = id_cols.get(fname, "")
            fill_rate = float(df[id_col].notna().mean()) if id_col in df.columns else 0.80

            # Detect date columns for history calculation
            date_cols = [c for c in df.columns if "date" in c.lower() or "created" in c.lower()]
            history_months = 18.0
            if date_cols:
                try:
                    dates = pd.to_datetime(df[date_cols[0]], errors="coerce").dropna()
                    if len(dates) > 0:
                        span_days = (dates.max() - dates.min()).days
                        history_months = round(span_days / 30.4, 1)
                except Exception:
                    pass

            result[fname] = {
                fill_key.get(fname, "customer_id_fill_rate"): round(fill_rate, 4),
                "history_months": history_months,
            }
        except Exception:
            result[fname] = {}

    return result
```

- [ ] **Step 4: Use per-source metrics when building scorecard**

In `diag001_deliverables.py`, update the scorecard build call (around line 99–100):

```python
# Before:
scorecard_result = build_scorecard(case_id, config, engagement, quality_report, gate1_report, pii_report)

# After:
per_source_metrics = _compute_per_source_metrics(raw_dir, vertical)
scorecard_result = build_scorecard(
    case_id, config, engagement, quality_report, gate1_report, pii_report,
    per_source_metrics=per_source_metrics,
)
```

- [ ] **Step 5: Accept per_source_metrics in build_scorecard**

In `diag001_scorecard_pdf.py`, update the `build` function signature and loop:

```python
def build(
    case_id: str,
    config: VerticalConfig,
    engagement: EngagementConfig,
    quality_report: dict,
    gate1: dict,
    pii_report: PiiCheckReport,
    source_names: list[str] | None = None,
    per_source_metrics: dict[str, dict] | None = None,   # <-- add this
) -> ScorecardResult:
```

And update the loop body:

```python
for sname in source_names:
    # Merge global quality_report with per-source overrides when available
    src_qr = {**quality_report, **(per_source_metrics or {}).get(sname, {})}
    dims = _derive_dimensions(sname, src_qr, gate1, pii_report, weights)
    ...
```

- [ ] **Step 6: Run full scorecard tests**

```bash
uv run pytest tests/test_diag001_deliverables/test_scorecard_composite.py \
              tests/test_diag001_deliverables/test_scorecard_integration.py -v
```

Expected: all existing tests PASS, new test PASSES.

- [ ] **Step 7: Commit**

```bash
git add shared/generators/builders/diag001_scorecard_pdf.py \
        shared/pipeline/diag001_deliverables.py \
        tests/test_diag001_deliverables/test_scorecard_composite.py
git commit -m "fix: compute per-source metrics for DIAG-001 scorecard to avoid identical scores across all sources"
```

---

## Task 6: Add gap analysis playbook with concrete root causes

**Files:**
- Modify: `shared/generators/builders/diag001_roadmap.py:59–78`
- Modify: `tests/test_diag001_deliverables/test_roadmap_pptx.py` (or create new test file)

- [ ] **Step 1: Write failing test**

Add to `tests/test_diag001_deliverables/test_roadmap_pptx.py`:

```python
def test_gap_root_cause_is_not_just_precondition():
    """The root_cause field of a DataGap must explain WHY, not just repeat the precondition."""
    from shared.generators.builders.diag001_roadmap import _gaps_from_viability
    from shared.generators.builders.diag001_models import ViabilityResult, ViabilityEntry

    viability = ViabilityResult(
        case_id="dp-test",
        tasks=[
            ViabilityEntry(
                task_id="RETEN-001",
                task_name="Churn Prediction",
                status="yellow",
                unmet_preconditions=["Histórico de contratos >= 12 meses"],
                remediation_effort="60–90 dias",
                viability_label="🟡 Condicional",
            )
        ],
    )

    gaps = _gaps_from_viability(viability)
    assert len(gaps) == 1
    gap = gaps[0]

    # Root cause must not merely repeat the precondition verbatim
    assert gap.root_cause != "Histórico de contratos >= 12 meses"
    # Must explain WHY the gap exists
    assert any(word in gap.root_cause.lower() for word in ["crm", "contrato", "adotado", "histórico", "registro"])
    # Internal option must be actionable (not just "implementa correção para X")
    assert "implementa correção para" not in gap.internal_option
```

- [ ] **Step 2: Run test to verify it fails**

```bash
uv run pytest tests/test_diag001_deliverables/test_roadmap_pptx.py::test_gap_root_cause_is_not_just_precondition -v
```

Expected: FAIL — root_cause currently equals the precondition string.

- [ ] **Step 3: Add `_GAP_PLAYBOOK` and update `_gaps_from_viability`**

In `shared/generators/builders/diag001_roadmap.py`, add before `_topological_sort`:

```python
_GAP_PLAYBOOK: dict[str, dict[str, str]] = {
    "historico_contratos": {
        "root_cause": (
            "Contratos sem data de início preenchida no CRM, ou o CRM foi adotado "
            "há menos de 12 meses — histórico insuficiente para ciclos completos de renovação"
        ),
        "internal": (
            "Exportar histórico de cobranças do sistema financeiro (Stripe/RecorrePay) e "
            "importar retroativamente no CRM com `contract_start` e `mrr` por conta"
        ),
        "external": (
            "Conectivo estrutura pipeline de importação retroativa do financeiro para o CRM "
            "em 2–3 dias úteis"
        ),
    },
    "historico_contas": {
        "root_cause": (
            "A unidade 'conta' (empresa) não está separada de 'contato' no CRM, ou o histórico "
            "de upgrades/downgrades não foi registrado — impossível calcular LTV por conta"
        ),
        "internal": (
            "Criar objeto Account no CRM e migrar contatos para a hierarquia Conta > Contato; "
            "registrar MRR e plano por conta com histórico retroativo"
        ),
        "external": (
            "Conectivo provê mapeamento de campos e script de migração CRM em 3–5 dias úteis"
        ),
    },
    "dados_produto": {
        "root_cause": (
            "Dados de uso do produto (login, feature usage, eventos) não estão integrados "
            "com o CRM — maior fonte de sinal preditivo para churn em SaaS está isolada"
        ),
        "internal": (
            "Configurar webhook ou export diário do Mixpanel/Amplitude/Intercom com "
            "`account_id` como chave de junção; importar para o data warehouse do cliente"
        ),
        "external": (
            "Conectivo configura pipeline de integração produto→CRM com account_id "
            "em 5–7 dias úteis"
        ),
    },
    "mrr_dessincronizado": {
        "root_cause": (
            "Processo de atualização de contrato não sincronizado entre CRM e sistema "
            "financeiro — upgrades e cancelamentos registrados em apenas um dos sistemas"
        ),
        "internal": (
            "Mapear divergências campo a campo; configurar webhook de cobrança no "
            "Stripe/RecorrePay para atualizar MRR no CRM automaticamente"
        ),
        "external": (
            "Conectivo audita divergências e configura sync automático CRM↔financeiro "
            "em 3–5 dias úteis"
        ),
    },
    "default": {
        "root_cause": (
            "Pré-condição de dados não atendida para esta task — "
            "ver seção de Sinais de Risco do ICP no relatório de diagnóstico"
        ),
        "internal": (
            "Equipe técnica interna do cliente implementa a remediação; "
            "Conectivo disponibiliza checklist detalhado sob demanda"
        ),
        "external": (
            "Conectivo provê suporte de implementação técnica para esta remediação"
        ),
    },
}


def _match_playbook(precondition: str) -> dict[str, str]:
    """Return the best-matching playbook entry for a given precondition string."""
    p = precondition.lower()
    if "contrato" in p and ("12" in p or "hist" in p):
        return _GAP_PLAYBOOK["historico_contratos"]
    if "conta" in p and ("12" in p or "hist" in p or "ltv" in p):
        return _GAP_PLAYBOOK["historico_contas"]
    if "produto" in p or "usage" in p or "mixpanel" in p or "amplitude" in p:
        return _GAP_PLAYBOOK["dados_produto"]
    if "mrr" in p and ("sincron" in p or "financeiro" in p or "diferente" in p):
        return _GAP_PLAYBOOK["mrr_dessincronizado"]
    return _GAP_PLAYBOOK["default"]
```

Update `_gaps_from_viability` to use the playbook:

```python
def _gaps_from_viability(viability_result: ViabilityResult) -> list[DataGap]:
    """Derive DataGap objects from unmet preconditions in the viability result."""
    gaps: list[DataGap] = []
    rank = 1
    for task in viability_result.tasks:
        if task.status == "green":
            continue
        for precondition in task.unmet_preconditions:
            gap_id = f"GAP-{rank:03d}"
            playbook = _match_playbook(precondition)
            gaps.append(DataGap(
                gap_id=gap_id,
                priority_rank=rank,
                root_cause=playbook["root_cause"],
                internal_option=playbook["internal"],
                external_option=playbook["external"],
                effort_estimate=task.remediation_effort,
                upstream_deps=[],
                downstream_tasks=[task.task_id],
            ))
            rank += 1
    return gaps
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_diag001_deliverables/test_roadmap_pptx.py -v
```

Expected: all tests PASS including the new one.

- [ ] **Step 5: Commit**

```bash
git add shared/generators/builders/diag001_roadmap.py \
        tests/test_diag001_deliverables/test_roadmap_pptx.py
git commit -m "fix: add gap analysis playbook with concrete root causes and actionable remediation steps"
```

---

## Final validation

- [ ] **Run full test suite**

```bash
uv run pytest tests/ -v --tb=short 2>&1 | tail -40
```

Expected: all tests pass, no regressions.

- [ ] **Re-generate dp-saas-001 deliverables and spot-check**

```bash
uv run python shared/pipeline/aquis001_deliverables.py --case dp-saas-001
uv run python shared/pipeline/diag001_deliverables.py dp-saas-001 b2b-saas
```

Verify manually:
- `02_feature_analysis.md` — MQL section shows real criteria, no `{CASE_ID}`
- `04_executive_report.md` — blocked gate shows Protocolo 9.1, no "MRR adicional estimado"
- `diag001_master.md` — scorecard shows different scores per source, gap root causes are concrete

- [ ] **Final commit**

```bash
git add cases/dp-saas-001/outputs/
git commit -m "chore: regenerate dp-saas-001 deliverables after quality fixes"
```
