# AQUIS-002 — Runbook de Execução

**Task**: Cohort Analysis por Canal de Aquisição  
**Pipeline**: `shared/pipeline/aquis002_deliverables.py`  
**Entregáveis gerados**: 5 arquivos (XLSX, PDF, PPTX) em `cases/{case-id}/outputs/aquis002/`

---

## Pré-requisitos

```bash
# Instalar dependências (se ainda não instaladas)
uv pip install -r requirements.txt
```

Confirme que as seguintes bibliotecas estão disponíveis:

```bash
uv run python -c "import pandas, openpyxl, matplotlib, pptx; print('ok')"
```

---

## Etapa 1 — Gerar os dados de cohort

O pipeline de entregáveis consome parquets pré-computados. Rode a análise de cohort primeiro:

```bash
uv run python -c "
from shared.pipeline.aquis002 import run
run('dp-pet-001')   # substitua pelo case-id desejado
"
```

Isso gera dois arquivos em `cases/{case-id}/data/processed/`:

| Arquivo | Conteúdo |
|---|---|
| `cohort_by_channel.parquet` | Retenção D30/D90/D180/D365 por canal |
| `ltv_channel.parquet` | LTV médio, receita total e N clientes por canal |

> **Atenção**: sem essa etapa, o pipeline de entregáveis falha com `MissingInputDataError`.

---

## Etapa 2 — Levantar o CAC por canal

O CAC (Custo de Aquisição por Cliente) **não está nos dados de pedidos** — ele vem do investimento em mídia, que só o cliente possui.

Pergunte ao cliente o gasto mensal médio por canal no período analisado e calcule:

```
CAC = investimento_mensal / novos_clientes_no_período
```

Formate como JSON para passar ao pipeline:

```json
{
  "google_search": 85.00,
  "meta": 120.00,
  "tiktok": 95.00,
  "email": 15.00,
  "influencer": 200.00,
  "organic": 0.00,
  "referral": 25.00
}
```

> Canais omitidos do JSON ficam com `n/d` em Payback e LTV:CAC, mas aparecem normalmente nas curvas de cohort.

---

## Etapa 3 — Gerar os entregáveis

```bash
uv run python -m shared.pipeline.aquis002_deliverables \
    --case-id     dp-pet-001 \
    --vertical    ecommerce \
    --client-label "Nome do Cliente" \
    --utm-coverage 0.85 \
    --cac-json '{"google_search": 85.0, "meta": 120.0, "tiktok": 95.0, "email": 15.0, "influencer": 200.0, "organic": 0.0, "referral": 25.0}'
```

### Parâmetros

| Parâmetro | Obrigatório | Descrição |
|---|---|---|
| `--case-id` | sim | ID do caso (ex: `dp-pet-001`, `dp-moda-001`, `dp-saas-001`) |
| `--vertical` | sim | `ecommerce` ou `b2b-saas` |
| `--client-label` | não | Nome do cliente nos relatórios (default: `"Cliente (case-id)"`) |
| `--analyst` | não | Nome do analista no rodapé (default: `"Conectivo"`) |
| `--utm-coverage` | não | Cobertura de UTM/canal como decimal, ex: `0.85` = 85% |
| `--cac-json` | não | JSON com CAC em R$ por canal (ver formato acima) |
| `--strict-pages` | não | Falha se Entregável 4 ultrapassar 15 páginas |

---

## Saídas geradas

Todos os arquivos ficam em `cases/{case-id}/outputs/aquis002/`:

| Arquivo | Entregável | Formato | Conteúdo |
|---|---|---|---|
| `01_cohort_curves.xlsx` | 1 | XLSX | 3 abas: Dados, gráfico de Retenção, gráfico de Receita |
| `01_cohort_curves.pdf` | 1 | PDF | Gráficos de retenção e receita acumulada por canal |
| `02_ltv_payback.xlsx` | 2 | XLSX | Tabela LTV/Payback com formatação condicional (verde/amarelo/vermelho) |
| `02_ltv_payback.pdf` | 2 | PDF | Tabela + caixa de benchmarks de referência |
| `03_budget_matrix.pdf` | 3 | PDF | Quadrante LTV × CAC (ou NRR × CAC para SaaS), 1 página A4 |
| `04_executive_report.pdf` | 4 | PDF | Relatório executivo completo com Declaração LGPD |
| `05_handoff_deck.pptx` | 5 | PPTX | Deck de 7 slides para a sessão de handoff (75 min) |
| `05_handoff_deck.pdf` | 5 | PDF | Export do deck |
| `manifest.json` | — | JSON | Metadados: PII check, contagem de páginas, flags de exceção |

---

## Verificando o resultado

```bash
uv run python -c "
import json
m = json.loads(open('cases/dp-pet-001/outputs/aquis002/manifest.json').read())
print('PII check:   ', m['pii_check'])
print('E4 páginas:  ', m['page_count_e4'])
print('Exceções:    ', m['exception_flags'])
print('Arquivos:    ', m['files'])
"
```

Resultado esperado:

```
PII check:    PASSED
E4 páginas:   <número ou None se pypdf ausente>
Exceções:     {'utm_coverage_low': False, 'all_channels_ltv_below_cac': False}
Arquivos:     ['01_cohort_curves.xlsx', '01_cohort_curves.pdf', ...]
```

---

## Casos com exceção

### Protocolo 9.1 — Cobertura de UTM < 70%

O relatório executivo (Entregável 4) inclui automaticamente um aviso quando `--utm-coverage` é inferior a 0.70 ou não é informado. Exemplo:

```bash
uv run python -m shared.pipeline.aquis002_deliverables \
    --case-id dp-moda-001 \
    --vertical ecommerce \
    --utm-coverage 0.55   # aciona Protocolo 9.1
```

### Protocolo 9.2 — LTV < CAC em todos os canais

Acionado automaticamente quando, com o CAC informado, todos os canais apresentam `LTV:CAC < 1`. O relatório inclui recomendação de priorizar RETEN-001 antes de realocar budget.

---

## Caso B2B SaaS

Para o caso `dp-saas-001`, use `--vertical b2b-saas`. As diferenças nos entregáveis:

- Entregável 1: eixo Y mostra **MRR Retention (%)** em vez de Receita Acumulada (R$)
- Entregável 2: inclui coluna **NRR 12m** com formatação condicional específica para SaaS
- Entregável 3: eixo Y do quadrante é **NRR 12 meses (%)** em vez de LTV
- Entregável 4: usa template SaaS com benchmarks de GRR/NRR/churn

```bash
# Rodar análise primeiro
uv run python -c "from shared.pipeline.aquis002 import run; run('dp-saas-001')"

# Gerar entregáveis
uv run python -m shared.pipeline.aquis002_deliverables \
    --case-id dp-saas-001 \
    --vertical b2b-saas \
    --client-label "SaaS Demo" \
    --cac-json '{"inbound": 800.0, "outbound": 2500.0, "referral": 400.0}'
```

---

## Rodando os três casos de uma vez

```bash
for CASE in dp-pet-001 dp-moda-001; do
    uv run python -c "from shared.pipeline.aquis002 import run; run('$CASE')"
    uv run python -m shared.pipeline.aquis002_deliverables \
        --case-id "$CASE" \
        --vertical ecommerce \
        --client-label "$CASE"
done

# SaaS separado
uv run python -c "from shared.pipeline.aquis002 import run; run('dp-saas-001')"
uv run python -m shared.pipeline.aquis002_deliverables \
    --case-id dp-saas-001 \
    --vertical b2b-saas
```
