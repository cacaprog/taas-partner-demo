# DIAG-001 Deliverables — Como Executar

Gera os 5 entregáveis formais do DIAG-001 (Data Readiness Audit) como PDFs, XLSX e PPTX.

## Pré-requisitos

```bash
# Dependências Python (já no requirements.txt)
uv pip install openpyxl python-pptx

# PDF (pdflatex via pandoc)
sudo apt-get install -y pandoc texlive-latex-base texlive-fonts-recommended texlive-latex-recommended
```

## Executar por caso

```bash
# B2B SaaS
uv run python cases/dp-saas-001/src/run_diag001_deliverables.py

# E-commerce Pet
uv run python cases/dp-pet-001/src/run_diag001_deliverables.py

# E-commerce Moda
uv run python cases/dp-moda-001/src/run_diag001_deliverables.py
```

## Executar com parâmetros customizados (demo)

```bash
DISABLE_PANDERA_IMPORT_WARNING=True \
uv run python -m shared.pipeline.diag001_deliverables \
  --case dp-saas-001 \
  --vertical b2b-saas \
  --client-label "Nome do Cliente" \
  --objective "Reduzir churn de contratos e aumentar expansão de conta"
```

Flags disponíveis:

| Flag | Descrição |
|------|-----------|
| `--case` | ID do caso (`dp-saas-001`, `dp-pet-001`, `dp-moda-001`) |
| `--vertical` | `b2b-saas`, `ecommerce-pet`, `ecommerce-moda` |
| `--client-label` | Nome do cliente nos entregáveis |
| `--objective` | Objetivo de negócio declarado |
| `--dpa-confirmed` | Confirma DPA — libera processamento de e-mail/telefone nos dados |

## Outputs gerados

Todos os arquivos ficam em `cases/{case-id}/outputs/diag001/`:

| Arquivo | Entregável |
|---------|-----------|
| `01_inventory_report.pdf` | Entregável 1 — Data Inventory Report |
| `02_scorecard.pdf` | Entregável 2 — Data Quality Scorecard (PDF) |
| `02_scorecard.xlsx` | Entregável 2 — Data Quality Scorecard (XLSX, 2 abas) |
| `04_roadmap.pdf` | Entregável 4 — Gap Analysis & Remediation Roadmap |
| `04_roadmap.pptx` | Entregável 4 — Slide deck (5 slides) |
| `05_handoff_brief.pdf` | Entregável 5 — Handoff Session Brief |
| `diag001_master.pdf` | Master PDF (todos os entregáveis concatenados) |
| `scorecard_full.json` | Scorecard estruturado por dimensão |
| `viability.json` | Matriz de viabilidade por task |
| `manifest.json` | Sumário da geração |

> O Entregável 3 (Viability Assessment) está embutido no `diag001_master.pdf` — não tem arquivo separado.

## QA Gate — verificar integridade

```bash
uv run python scripts/quality-gate.py --check-diag001
```

Verifica: presença de todos os arquivos, schema do scorecard, ≥ 3 tasks na viabilidade, alerta de deadline de gravação da sessão de handoff.

## Registrar sessão de handoff (pós-entrega)

```python
from datetime import datetime, timezone
from shared.generators.builders.diag001_handoff import record_session, record_recording

# Registrar sessão agendada
record_session(
    case_id="dp-saas-001",
    scheduled_datetime=datetime(2026, 6, 15, 14, 0, tzinfo=timezone.utc),
    decisor_confirmed=True,
)

# Após a sessão: registrar link da gravação (prazo: 24h)
record_recording("dp-saas-001", "https://drive.google.com/...")
```

## Testes

```bash
uv run pytest tests/test_diag001_deliverables/ -v
```

64 testes — unit + integração completa do pipeline.
