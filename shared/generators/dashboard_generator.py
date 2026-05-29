from __future__ import annotations
import argparse
import sys
from datetime import date
from pathlib import Path

from .errors import GateDependencyError, InputValidationError, OutputValidationError
from .models import DashboardContext
from .readers.cases_reader import get_case, get_contracted_tasks
from .readers.qa_readers import read_gate4_report
from .template_engine import get_template
from .validator import DashboardValidator


class DashboardGenerator:

    def __init__(self, case_id: str, output_dir: str | None = None):
        self.case_id = case_id
        self._cases_root = Path(__file__).parents[2] / "cases"
        self._output_dir = Path(output_dir) if output_dir else self._cases_root / case_id / "outputs"

    # ── Public API ────────────────────────────────────────────────────────

    def validate_inputs(self) -> None:
        """Raise InputValidationError if required files are missing."""
        gate4 = self._cases_root / self.case_id / "qa" / "gate4_report.json"
        if not gate4.exists():
            raise InputValidationError(
                f"gate4_report.json not found for {self.case_id} — run Gate 4 validator first",
                missing_file=str(gate4),
            )

    def check_gate_status(self) -> None:
        """Raise GateDependencyError if Gate 4 has not passed."""
        import json
        gate4_path = self._cases_root / self.case_id / "qa" / "gate4_report.json"
        if not gate4_path.exists():
            return  # validate_inputs already handles this
        with open(gate4_path) as f:
            report = json.load(f)
        if report.get("status") != "PASSED":
            raise GateDependencyError(
                f"Gate 4 has not passed for {self.case_id} (status: {report.get('status')})",
                gate="4",
                check="status",
            )

    def build_context(self) -> DashboardContext:
        """Assemble the full template context from pipeline artifacts."""
        from .builders.case_builder import CaseSummaryBuilder
        from .builders.task_builder import TaskSectionBuilder
        from .builders.timeline_builder import TimelineEventBuilder

        case_summary = CaseSummaryBuilder(self.case_id).build()
        contracted_tasks = get_contracted_tasks(self.case_id)
        task_sections = TaskSectionBuilder(self.case_id, contracted_tasks).build()
        timeline = TimelineEventBuilder(self.case_id).build()

        return DashboardContext(
            case=case_summary,
            tasks=task_sections,
            timeline=timeline,
            generated_at=date.today().isoformat(),
        )

    def render(self, ctx: DashboardContext) -> str:
        """Render the Jinja2 template with the provided context."""
        from pathlib import Path as _Path
        css_path = _Path(__file__).parent.parent / "templates" / "client-dashboard" / "styles" / "main.css"
        css_content = css_path.read_text(encoding="utf-8")

        # Embed Plotly JS once if any task section has charts
        has_charts = any(len(t.get("charts", [])) > 0 for t in ctx["tasks"])
        plotly_js = ""
        if has_charts:
            try:
                import plotly.offline as _po
                plotly_js = _po.get_plotlyjs()
            except Exception:
                plotly_js = ""

        tmpl = get_template("dashboard.html.j2")
        return tmpl.render(**ctx, css_content=css_content, plotly_js=plotly_js)

    def write(self, html: str) -> Path:
        """Validate and write the rendered HTML to the output directory."""
        contracted_tasks = get_contracted_tasks(self.case_id)
        validator = DashboardValidator()
        violations = validator.validate(html, self.case_id, contracted_tasks)
        if violations:
            raise OutputValidationError(
                f"Dashboard validation failed with {len(violations)} violation(s)",
                violations=violations,
            )
        self._output_dir.mkdir(parents=True, exist_ok=True)
        out_path = self._output_dir / "dashboard_client.html"
        out_path.write_text(html, encoding="utf-8")
        print(f"Dashboard written → {out_path}")
        return out_path


# ── CLI entry point ───────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(description="Generate client-facing case dashboard")
    parser.add_argument("--case-id", required=True, choices=["dp-pet-001", "dp-moda-001", "dp-saas-001"])
    parser.add_argument("--output-dir", default=None, help="Override output directory")
    parser.add_argument("--dry-run", action="store_true", help="Validate inputs and render without writing")
    args = parser.parse_args()

    gen = DashboardGenerator(case_id=args.case_id, output_dir=args.output_dir)

    try:
        gen.validate_inputs()
    except InputValidationError as e:
        print(f"[ERROR] Input validation failed: {e}", file=sys.stderr)
        sys.exit(1)

    try:
        gen.check_gate_status()
    except GateDependencyError as e:
        print(f"[ERROR] Gate dependency not met: {e}", file=sys.stderr)
        sys.exit(2)

    ctx = gen.build_context()
    html = gen.render(ctx)

    if args.dry_run:
        print(f"[DRY RUN] Dashboard rendered successfully ({len(html.encode())/1024:.0f}KB) — no file written")
        return

    try:
        gen.write(html)
    except OutputValidationError as e:
        print(f"[ERROR] Output validation failed: {e}", file=sys.stderr)
        for v in e.violations:
            print(f"  · {v}", file=sys.stderr)
        sys.exit(3)


if __name__ == "__main__":
    main()
