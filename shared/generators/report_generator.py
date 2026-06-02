"""Report generator for Universal Output Template — TaaS Catalog Reports.

Generates HTML reports from ReportContext by orchestrating content maps and
Jinja2 template rendering.
"""

from __future__ import annotations

from pathlib import Path

from .builders.icp_adapter import IcpAdapter
from .errors import InputValidationError
from .report_models import ReportContext
from .template_engine import get_report_template


def _ensure_registry() -> None:
    """Import all content map modules to populate REGISTRY.

    This function is called before accessing REGISTRY to ensure all task
    content maps are loaded and registered. Add new content map modules here
    as they are created (DIAG-001, etc.).
    """
    from .builders.content_maps import aquis001_map  # noqa: F401
    from .builders.content_maps import aquis002_map  # noqa: F401
    from .builders.content_maps import diag001_map  # noqa: F401
    from .builders.content_maps import expan001_map  # noqa: F401
    from .builders.content_maps import reten001_map  # noqa: F401


class ReportGenerator:
    """Generate HTML reports for TaaS Catalog tasks.

    Orchestrates:
    1. Looking up task content map from REGISTRY
    2. Building ReportContext from pipeline artifacts
    3. Rendering Jinja2 template with context
    """

    def __init__(self, case_id: str, task_id: str, output_dir: str | None = None):
        """Initialize report generator for a specific case and task.

        Args:
            case_id: Case folder identifier (e.g. "dp-saas-001").
            task_id: Catalog task identifier (e.g. "AQUIS-001").
            output_dir: Override default output directory. Defaults to
                <cases_root>/<case_id>/outputs.
        """
        self.case_id = case_id
        self.task_id = task_id
        self._cases_root = Path(__file__).parents[2] / "cases"
        self._output_dir = (
            Path(output_dir) if output_dir else self._cases_root / case_id / "outputs"
        )

    def build_context(self) -> ReportContext:
        """Look up task content map and build ReportContext from artifacts.

        Returns:
            A fully populated ReportContext ready for template rendering.

        Raises:
            InputValidationError: If task_id is not registered in REGISTRY.
        """
        _ensure_registry()

        from .builders.content_maps import REGISTRY

        if self.task_id not in REGISTRY:
            raise InputValidationError(
                f"No content map registered for {self.task_id}",
                missing_file=self.task_id,
            )

        raw_context = REGISTRY[self.task_id].build(self.case_id)
        return IcpAdapter().apply(raw_context, raw_context["icp"])

    def render_html(self, context: ReportContext) -> str:
        """Render Jinja2 template with ReportContext.

        Args:
            context: Fully populated ReportContext from build_context().

        Returns:
            Rendered HTML string ready for writing or display.
        """
        tmpl = get_report_template("report.html.j2")
        return tmpl.render(**context)

    def smoke_test(self, html: str) -> list[str]:
        """Return violation strings. Empty list = smoke test passed.

        Validates that the rendered HTML contains:
        - All 4 required panels (verdict, insights, actions, data)
        - 3-4 metric boxes
        - At most 4 action rows

        Args:
            html: Rendered HTML string to validate.

        Returns:
            List of violation strings. Empty list means smoke test passed.
        """
        import re

        violations = []

        # Check for all 4 required panels
        for panel_id in ("panel-verdict", "panel-insights", "panel-actions", "panel-data"):
            if f'id="{panel_id}"' not in html:
                violations.append(f"Missing panel: #{panel_id}")

        # Count metric boxes (must be 3-4)
        metric_boxes = len(re.findall(r'class="metric-box"', html))
        if metric_boxes < 3 or metric_boxes > 4:
            violations.append(f"Metric box count must be 3-4, got {metric_boxes}")

        # Count action rows (must be ≤4)
        action_rows = len(re.findall(r'class="action-row ', html))
        if action_rows > 4:
            violations.append(f"Action row count must be ≤4, got {action_rows}")

        return violations
