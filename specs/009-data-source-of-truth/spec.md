# Spec 009 — Data Source of Truth & Artifact Catalog

**Status**: draft  
**Branch sugerido**: `009-data-source-of-truth`  
**Contexto**: continuação da sessão de 2026-06-04 onde foram identificadas brechas de sincronização entre `DashboardGenerator` e `ReportGenerator`

---

## Problema

O projeto tem dois consumidores lendo os mesmos artefatos de pipeline por caminhos completamente diferentes, sem contrato entre eles:

```
Pipeline (reten001.py, diag001.py, ...)
   └─ escreve: churn_scores.csv, gate3_report.json, scorecard_full.json...

DashboardGenerator                      ReportGenerator
   └─ shared/generators/readers/            └─ content_maps/ (I/O direto)
        qa_readers.py                            open(gate3_path)
        parquet_reader.py                        pd.read_csv(churn_scores_path)
        winback_reader.py                        json.load(sc_path)
        └─ dashboard_client.html                 └─ report_RETEN-001.html/pdf
```

### Consequências observadas (sessão 2026-06-04)

| Sintoma | Causa raiz |
|---|---|
| Gráfico DIAG-001 sempre vazio no dashboard | `diag_charts.py` lia `scorecard.json` (sem `sources`); dados reais em `scorecard_full.json` |
| `segmentation_dashboard.html` nunca "available" | `deliverable_builder.py` hardcodava `segmentation_dashboard.html`; pipeline escreve `dashboard_segments.html` |
| `churn_history` e `winback_segments` sempre vazios | Readers implementados, pipeline nunca gerou os arquivos |
| Reports e dashboard dessincronizados após re-run | Cada consumidor lê por código próprio; sem invalidação cruzada |

### Problema estrutural

Os `content_maps` fazem I/O direto — **bypassando completamente a camada `readers/`**. Se um arquivo muda de nome ou schema, é necessário corrigir em dois lugares independentes. Não existe contrato formal entre o que o pipeline produz e o que os consumidores esperam.

---

## Solução: 3 camadas complementares

### Camada 1 — Reader Layer unificada (prioridade alta)

**O quê**: migrar todos os `open()` / `read_csv()` / `json.load()` diretos dos `content_maps` para funções nos `readers/` existentes.

**I/O direto atual a migrar:**

| Arquivo | Leitura direta | Reader a criar/usar |
|---|---|---|
| `aquis001_map.py:61` | `open(lead_scores_path)` | `read_lead_scores(case_id)` |
| `aquis001_map.py:83` | `open(gate3_path)` | `read_gate3_report(case_id)` ✅ já existe |
| `aquis002_map.py:49` | `pd.read_csv(channel_file)` | `read_channel_ranking(case_id)` |
| `diag001_map.py:50` | `open(gate1_path)` | `read_gate1_report(case_id)` ✅ já existe |
| `diag001_map.py:57` | `open(sc_path)` → `scorecard.json` | `read_scorecard_json(case_id)` ✅ já existe |
| `diag001_map.py:63` | `open(via_path)` → `viability.json` | `read_viability_json(case_id)` |
| `expan001_map.py:84` | `open(data_file)` → `segments_score_file.csv` | `read_segments_score(case_id)` |
| `reten001_map.py:70` | `open(churn_scores_path)` | `read_score_records(case_id)` ✅ já existe (adaptar) |
| `reten001_map.py:98` | `open(gate3_path)` | `read_gate3_report(case_id)` ✅ já existe |

**Resultado**: um único lugar para alterar quando o pipeline muda um filename ou schema. Ambos os geradores passam pela mesma camada de I/O.

**Arquivos a modificar**: `shared/generators/readers/qa_readers.py`, `shared/generators/readers/parquet_reader.py` (novas funções), e todos os `content_maps/*.py`.

---

### Camada 2 — Data Catalog estático (`tracker/data_catalog.yaml`)

**O quê**: declaração explícita de quais artefatos cada task produz, quais consumers os leem e qual é o schema esperado. Não é código — é documentação executável.

**Formato proposto:**

```yaml
# tracker/data_catalog.yaml
tasks:
  DIAG-001:
    pipeline: shared/pipeline/diag001.py
    artifacts:
      - role: scorecard_summary
        path: outputs/scorecard.json
        schema_version: "1.0"
        consumers: [dashboard, report]
      - role: scorecard_full
        path: outputs/diag001/scorecard_full.json
        schema_version: "1.0"
        consumers: [dashboard]
      - role: gate1_report
        path: qa/gate1_report.json
        schema_version: "1.0"
        consumers: [dashboard, report]
      - role: viability
        path: outputs/diag001/viability.json
        schema_version: "1.0"
        consumers: [report]

  RETEN-001:
    pipeline: shared/pipeline/reten001.py
    artifacts:
      - role: churn_scores
        path: outputs/churn_scores.csv
        schema_version: "1.1"   # v1.1 adicionou avg_ticket (2026-06-04)
        consumers: [dashboard, report]
      - role: churn_history
        path: outputs/churn_history.parquet
        schema_version: "1.0"
        consumers: [dashboard]
      - role: winback_segments
        path: outputs/winback_segments.csv
        schema_version: "1.0"
        consumers: [dashboard]
      - role: gate3_report
        path: qa/gate3_report.json
        schema_version: "1.0"
        consumers: [dashboard, report]

  EXPAN-001:
    pipeline: shared/pipeline/expan001.py
    artifacts:
      - role: segments_score
        path: outputs/segments_score_file.csv
        schema_version: "1.0"
        consumers: [dashboard, report]
      - role: segmentation_dashboard
        path: outputs/dashboard_segments.html    # era segmentation_dashboard.html — corrigido 2026-06-04
        schema_version: "1.0"
        consumers: [dashboard]

  AQUIS-001:
    pipeline: shared/pipeline/aquis001.py
    artifacts:
      - role: lead_scores
        path: outputs/lead_scores.csv
        schema_version: "1.0"
        consumers: [dashboard, report]
      - role: gate3_report
        path: qa/gate3_report.json
        schema_version: "1.0"
        consumers: [report]

  AQUIS-002:
    pipeline: shared/pipeline/aquis002.py
    artifacts:
      - role: channel_ranking
        path: outputs/channel_ranking.csv
        schema_version: "1.0"
        consumers: [dashboard, report]
      - role: budget_memo
        path: outputs/budget_reallocation_memo.md
        schema_version: "1.0"
        consumers: [dashboard]
```

**Uso prático**: um script `validate_catalog.py` pode checar, para um dado `case_id`, se todos os artefatos declarados existem e se o `schema_version` registrado no manifest bate com o catalog. Pode ser adicionado ao Gate 4.

---

### Camada 3 — Artifact Manifest padronizado (disciplina de pipeline)

**O quê**: cada pipeline step já escreve `manifest.json` em alguns tasks, mas com esquemas inconsistentes. Padronizar em um schema único.

**Schema atual (inconsistente):**
- `aquis002/manifest.json` → `{ "files": ["01_cohort_curves.xlsx", ...] }` (lista de strings)
- `diag001/manifest.json` → `{ "files": { "02_scorecard.pdf": "cases/.../..." } }` (dict com paths absolutos)
- `aquis001/manifest.json` → `{ "entries": [...] }` (estrutura diferente)

**Schema proposto (padronizado):**

```json
{
  "case_id": "dp-pet-001",
  "task_id": "RETEN-001",
  "schema_version": "1.1",
  "generated_at": "2026-06-04T19:00:00Z",
  "gate_status": {
    "gate3": "PASSED_WITH_WARNINGS",
    "gate4": "PASSED"
  },
  "artifacts": [
    { "role": "churn_scores",    "path": "outputs/churn_scores.csv",        "size_bytes": 843201 },
    { "role": "churn_history",   "path": "outputs/churn_history.parquet",   "size_bytes": 4096 },
    { "role": "winback_segments","path": "outputs/winback_segments.csv",    "size_bytes": 512 },
    { "role": "gate3_report",    "path": "qa/gate3_report.json",            "size_bytes": 1024 }
  ]
}
```

O manifest é escrito ao final de cada `run()` do pipeline e salvo em `outputs/{task_id_lower}/manifest.json`. Os readers validam que o artefato que vão ler está declarado no manifest antes de abrir o arquivo.

---

## Sequência de implementação sugerida

| # | Tarefa | Esforço | Impacto |
|---|---|---|---|
| 1 | Criar funções faltantes em `readers/` (`read_viability_json`, `read_channel_ranking`, `read_lead_scores`, `read_segments_score`) | ~30 min | Completa a reader layer |
| 2 | Migrar I/O direto dos `content_maps` para usar `readers/` | ~1h | Elimina duplicação de I/O |
| 3 | Escrever `tracker/data_catalog.yaml` com todos os artefatos mapeados | ~30 min | Source of truth documentado |
| 4 | Script `shared/validators/validate_catalog.py` — verifica existência + schema_version | ~45 min | Detecta drift automaticamente |
| 5 | Padronizar manifests nos pipelines que ainda não os têm (reten001, expan001) | ~45 min | Rastreabilidade por run |
| 6 | Plugar `validate_catalog` no Gate 4 de cada task | ~30 min | Garante sincronização antes de handoff |

**Total estimado**: ~4h de trabalho focado.

---

## Critérios de sucesso

- Nenhum `content_map` faz `open()` ou `pd.read_csv()` diretamente — tudo passa por `readers/`
- `tracker/data_catalog.yaml` lista todos os artefatos de todos os tasks com `role`, `path` e `consumers`
- `validate_catalog.py` roda limpo para todos os 3 cases após um pipeline completo
- Renomear um arquivo de output requer mudança em **1 lugar** (`readers/`) e **1 lugar** (catalog), não N

---

## Arquivos que serão criados/modificados

```
shared/generators/readers/
  qa_readers.py              ← novas funções: read_viability_json, read_lead_scores, read_segments_score
  parquet_reader.py          ← nova função: read_channel_ranking (é CSV mas vai aqui ou em qa_readers)

shared/generators/builders/content_maps/
  diag001_map.py             ← migrar 3 open() para readers
  reten001_map.py            ← migrar 2 open() para readers
  aquis001_map.py            ← migrar 2 open() para readers
  aquis002_map.py            ← migrar 1 pd.read_csv() para readers
  expan001_map.py            ← migrar 1 open() para readers

shared/validators/
  validate_catalog.py        ← novo

tracker/
  data_catalog.yaml          ← novo
```
