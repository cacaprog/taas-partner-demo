"""Entregável 1 — Data Inventory Report builder."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from .diag001_models import DataSource, EngagementConfig
from .diag001_pdf_utils import compile_pdf
from .diag001_vertical_config import VerticalConfig

_TEMPLATES_DIR = Path(__file__).parents[2] / "templates" / "diag001"


def build(
    case_id: str,
    config: VerticalConfig,
    engagement: EngagementConfig,
    sources: list[DataSource],
    overlaps: list | None = None,
    gaps: list | None = None,
) -> Path:
    """Render and compile Entregável 1 — Data Inventory Report.

    Returns the path to the generated Markdown file (PDF path attempted alongside).
    """
    if not sources:
        raise ValueError(f"[{case_id}] No data sources provided for inventory report.")

    source_names = {s.source_name for s in sources}
    for s in sources:
        for overlap_target in s.overlaps_with:
            if overlap_target not in source_names:
                raise ValueError(
                    f"[{case_id}] Source '{s.source_name}' references unknown source '{overlap_target}' in overlaps_with."
                )

    env = Environment(loader=FileSystemLoader(str(_TEMPLATES_DIR)), autoescape=False)
    template = env.get_template("01_inventory.md.j2")

    rendered = template.render(
        engagement=engagement,
        config=config,
        sources=sources,
        overlaps=overlaps or [],
        gaps=gaps or [],
    )

    out_dir = Path(f"cases/{case_id}/outputs/diag001")
    out_dir.mkdir(parents=True, exist_ok=True)

    md_path = out_dir / "01_inventory_report.md"
    md_path.write_text(rendered, encoding="utf-8")

    pdf_path = out_dir / "01_inventory_report.pdf"
    compile_pdf(md_path, pdf_path)

    return md_path
