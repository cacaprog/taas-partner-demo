# Contract: ReportContext Interface

**Feature**: `008-output-template-design`  
**Date**: 2026-06-02

---

## TaskContentMap Protocol

Every task that produces a client-facing report must implement the `TaskContentMap` protocol:

```python
class TaskContentMap(Protocol):
    task_id: ClassVar[str]           # e.g., "AQUIS-001"
    supported_icps: ClassVar[list]   # ["b2b_saas"] or ["b2b_saas", "ecommerce"]

    def build(self, case_id: str) -> ReportContext:
        """
        Read pipeline artifacts from cases/{case_id}/ and return a ReportContext.
        
        Preconditions:
          - Gate 3 report must exist and have status PASSED for ML tasks
          - Score file must exist for ML model tasks
          - QA gate reports must exist for diagnostic tasks

        Postconditions:
          - Returned context passes ReportValidator.validate() without violations
          - All monetary values use canonical (pre-ICP) labels
          - All text fields are in Brazilian Portuguese
          - No [PLACEHOLDER] or empty string values in required fields
        """
```

---

## IcpAdapter Interface

```python
class IcpAdapter:
    def apply(self, context: ReportContext, icp: Literal["b2b_saas", "ecommerce"]) -> ReportContext:
        """
        Apply ICP differentiation rules to a canonical ReportContext.
        
        Pure function: returns a new ReportContext, never mutates the input.
        
        B2B SaaS rules applied:
          - Monetary values expressed as MRR
          - Unit-of-analysis text: "conta" / "contas"
          - Segment labels: SMB, Mid-Market, Enterprise
          - ActionRow.automation_restriction = True for Mid-Market and Enterprise
          - ActionRow.urgency_tag = "Renovação ≤ X dias" when days_until_renewal is critical
          - NRR and GRR present in PanelInsights.block_b for RETEN-001 and EXPAN-001
        
        E-commerce rules applied:
          - Monetary values expressed as LTV or receita
          - Unit-of-analysis text: "cliente" / "clientes"
          - RFM segment names spelled out in full
          - PanelInsights.block_b.calibration_note set when vertical is relevant
          - ActionRow notes is_subscriber status when relevant
        """
```

---

## ReportGenerator Public API

```python
class ReportGenerator:
    def __init__(self, case_id: str, task_id: str, output_dir: str | None = None): ...

    def build_context(self) -> ReportContext:
        """Delegate to the appropriate TaskContentMap, then apply IcpAdapter."""

    def render_html(self, context: ReportContext) -> str:
        """Render the universal shell Jinja2 template with the context."""

    def render_pdf(self, html: str, output_path: Path) -> Path:
        """Convert the rendered HTML to PDF via WeasyPrint."""

    def smoke_test(self, html: str) -> list[str]:
        """
        Return a list of violation strings. Empty list = smoke test passed.
        
        Assertions:
          1. HTML contains id="panel-verdict"
          2. HTML contains id="panel-insights"
          3. HTML contains id="panel-actions"
          4. HTML contains id="panel-data"
          5. Action row count in HTML is 1–4
          6. Metric box count in HTML is 3 or 4
        """

    def write(self, case_id: str, html: str) -> Path:
        """Validate via smoke_test, write HTML to cases/{case_id}/outputs/report_{task_id}.html"""
```

---

## Jinja2 Template Contract

The universal shell template (`output-report/report.html.j2`) expects a flat namespace of the `ReportContext` fields plus the following Jinja2 globals (provided by the template engine):

| Global | Type | Source |
|---|---|---|
| `css` | `str` | Inlined `report.css` content |
| `font_face_css` | `str` | Inlined font-face declarations |

The template must expose four HTML elements with the following IDs:

| ID | Panel |
|---|---|
| `panel-verdict` | 01 — Verdict |
| `panel-insights` | 02 — Insights |
| `panel-actions` | 03 — Actions |
| `panel-data` | 04 — Data |

These IDs are the targets of the smoke test assertions.

---

## Error Behavior

| Condition | Error |
|---|---|
| Content map raises an exception during `build()` | `InputValidationError` with task and case context |
| `ReportValidator.validate()` finds violations | `OutputValidationError` with violation list |
| `smoke_test()` returns non-empty list | `OutputValidationError`; report NOT written; Gate 4 status set to FAILED |
| WeasyPrint fails to produce PDF | `OutputValidationError` with WeasyPrint error message |
