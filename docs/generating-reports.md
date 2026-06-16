# Generating Task Reports

The `ReportGenerator` produces a 4-panel HTML report and a PDF for any TaaS task + case combination.

## CLI

```bash
uv run python -m shared.generators.report_generator \
  --case-id <case-id> \
  --task-id <task-id>
```

Writes two files to `cases/<case-id>/outputs/`:
- `report_<task-id>.html`
- `report_<task-id>.pdf`

### Available cases

| Case ID | Vertical |
|---|---|
| `dp-saas-001` | B2B SaaS |
| `dp-pet-001` | E-commerce (pet) |
| `dp-moda-001` | E-commerce (moda) |

### Available tasks

| Task ID | Title |
|---|---|
| `AQUIS-001` | Lead Scoring |
| `AQUIS-002` | Canais de Aquisição |
| `RETEN-001` | Churn Prediction |
| `DIAG-001` | Diagnóstico de Dados |
| `DIAG-001b` | Diagnóstico de Funil |
| `EXPAN-001` | Expansão de Conta / LTV |

### Options

| Flag | Description |
|---|---|
| `--dry-run` | Render and validate without writing files |
| `--output-dir <path>` | Override the default output directory |

### Examples

```bash
# Generate AQUIS-001 for the B2B SaaS case
uv run python -m shared.generators.report_generator \
  --case-id dp-saas-001 \
  --task-id AQUIS-001

# Validate a report without writing it
uv run python -m shared.generators.report_generator \
  --case-id dp-pet-001 \
  --task-id AQUIS-002 \
  --dry-run

# Write to a custom directory
uv run python -m shared.generators.report_generator \
  --case-id dp-saas-001 \
  --task-id DIAG-001 \
  --output-dir /tmp/reports
```

## Python API

```python
from shared.generators.report_generator import ReportGenerator

gen = ReportGenerator("dp-saas-001", "AQUIS-001")
ctx = gen.build_context()
html = gen.render_html(ctx)
gen.write(html)  # writes HTML + PDF; raises OutputValidationError on failure
```

To get just the HTML string without writing files:

```python
html = gen.render_html(gen.build_context())
```

To export PDF only:

```python
from pathlib import Path
gen.render_pdf(html, Path("/tmp/report.pdf"))
```

## How it works

1. `build_context()` looks up the task's content map from the registry, reads pipeline artifacts from `cases/<case-id>/outputs/`, and applies ICP differentiation rules.
2. `render_html()` feeds the context into the universal 4-panel Jinja2 shell (`shared/templates/output-report/report.html.j2`).
3. `write()` runs a smoke test (checks all 4 panel IDs, metric box count, action row count), then writes the HTML and calls WeasyPrint to produce the PDF.

The smoke test also runs automatically as part of **Gate 4** validation for any registered task.
