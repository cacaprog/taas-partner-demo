"""AQUIS-001 Entregavel 3 -- Integration Doc (1-page A4 PDF)."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from shared.generators.builders.aquis001_models import EngagementConfig, VerticalConfig
from shared.generators.builders.aquis002_pdf_utils import count_pages

_SCHEMA_SAAS = """| Coluna | Tipo | Descricao | PII? |
|--------|------|-----------|------|
| lead_id | str | ID do lead (anonimizado) | nao |
| company_name | str | Nome da empresa | sim* |
| lead_source | str | Canal de origem do lead | nao |
| lead_score | float | Probabilidade de conversao (0.0-1.0) | nao |
| priority_tier | str | hot / warm / nurture / suppress | nao |
| top_factor_1 | str | Principal fator do score | nao |
| top_factor_2 | str | Segundo fator | nao |
| top_factor_3 | str | Terceiro fator | nao |
| recommended_approach | str | Abordagem recomendada para o SDR | nao |
| suggested_sla | str | Prazo sugerido para contato | nao |
| company_size | str | Faixa de porte (SMB/Mid-Market) | nao |
| vertical | str | Setor da empresa | nao |
| contact_title | str | Cargo do contato | sim* |
| score_date | str | Data de geracao do score | nao |

*Permitido no arquivo operacional do SDR; nao usar em analises ou relatorios."""

_SCHEMA_ECOMM = """| Coluna | Tipo | Descricao | PII? |
|--------|------|-----------|------|
| lead_id | str | ID do lead (anonimizado) | nao |
| lead_score | float | Probabilidade de assinar (0.0-1.0) | nao |
| priority_tier | str | hot / warm / nurture / suppress | nao |
| top_factor_1 | str | Principal fator do score | nao |
| top_factor_2 | str | Segundo fator | nao |
| top_factor_3 | str | Terceiro fator | nao |
| recommended_approach | str | Abordagem recomendada | nao |
| suggested_sla | str | Prazo sugerido para contato | nao |
| referral_flag | bool | Indicado por assinante existente? | nao |
| trial_completed | bool | Completou o trial/degustacao? | nao |
| days_in_base | int | Dias na base sem converter | nao |
| score_date | str | Data de geracao do score | nao |"""


def build(
    config: EngagementConfig,
    vconfig: VerticalConfig,
    output_dir: Path,
) -> tuple[Path, Path | None]:
    """Build Integration Doc Markdown and 1-page PDF (Entregavel 3).

    Returns (md_path, pdf_path). pdf_path is None if pandoc unavailable.
    """
    schema = _SCHEMA_SAAS if config.icp == "saas" else _SCHEMA_ECOMM
    workflow = vconfig.integration_context

    md_content = f"""# Documentacao de Integracao -- AQUIS-001 Score File

**Cliente**: {config.client_label} | **Data**: {config.engagement_date} | **ICP**: {config.icp.upper()}

---

## Schema do Score File (`01_score_file.csv`)

{schema}

## View Recomendada no CRM ({workflow})

Configurar uma view de priorizacao com os filtros abaixo:

- **Filtro**: `priority_tier` IN ('hot', 'warm')
- **Ordenacao**: `lead_score` DESC
- **Colunas a exibir**: `company_name`, `contact_title`, `lead_score`, `priority_tier`, `top_factor_1`, `recommended_approach`, `suggested_sla`

## Frequencia de Atualizacao

Re-scoring **semanal** recomendado. Para atualizar: (1) re-executar `aquis001.py` para regenerar `lead_scores.csv`; (2) re-executar `aquis001_deliverables.py` para atualizar `01_score_file.csv`.

## Uso Operacional vs. Analitico

| Uso | Colunas permitidas |
|-----|-------------------|
| Operacional (SDR) | Todos os campos, incluindo `company_name` e `contact_title` |
| Analitico / relatorios | Somente campos sem PII (`lead_id`, scores, fatores, tiers) |

**LGPD**: `company_name` e `contact_title` sao dados operacionais -- nao usar em dashboards publicos ou relatorios externos. E-mail e CPF nunca estao presentes neste arquivo.
"""

    output_dir.mkdir(parents=True, exist_ok=True)
    md_path = output_dir / "03_integration_doc.md"
    md_path.write_text(md_content, encoding="utf-8")

    # ── Compile PDF (compact margins for 1-page target) ───────────────────────
    pdf_path = output_dir / "03_integration_doc.pdf"
    ok = _compile_compact_pdf(md_path, pdf_path)
    if not ok:
        pdf_path = None
    else:
        pages = count_pages(pdf_path)
        if pages is not None and pages != 1:
            print(f"  [WARN] 03_integration_doc.pdf has {pages} pages (target: 1)")

    print(f"  [AQUIS-001] Entregavel 3: {md_path}" + (" + PDF" if pdf_path else " (no PDF)"))
    return md_path, pdf_path


def _compile_compact_pdf(md_path: Path, pdf_path: Path) -> bool:
    """Compile Markdown to PDF with narrow margins for 1-page fit."""
    if not shutil.which("pandoc"):
        print(f"  [WARN] pandoc not found -- skipping PDF for {md_path.name}")
        return False

    # Sanitize unicode
    from shared.generators.builders.aquis002_pdf_utils import _sanitize_for_latex
    sanitized = _sanitize_for_latex(md_path.read_text(encoding="utf-8"))

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".md", delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write(sanitized)
        tmp_path = Path(tmp.name)

    try:
        result = subprocess.run(
            [
                "pandoc", str(tmp_path), "-o", str(pdf_path),
                "--pdf-engine=pdflatex",
                "-V", "geometry:margin=1.2cm",
                "-V", "fontsize=9pt",
            ],
            capture_output=True,
            text=True,
        )
    finally:
        tmp_path.unlink(missing_ok=True)

    if result.returncode != 0:
        print(f"  [WARN] pandoc failed for {md_path.name}: {result.stderr[:200]}")
        return False
    return True
