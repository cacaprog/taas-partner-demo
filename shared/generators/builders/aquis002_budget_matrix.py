"""Entregavel 3 -- Budget Decision Matrix 1-page PDF builder for AQUIS-002."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from .aquis002_models import BudgetMatrixPoint, ChannelSummary, CohortSeries, EngagementConfig, IcpConfig

_QUADRANT_TEXTS = {
    "scale":    "Escalar -- maior retorno\npor real investido",
    "optimize": "Otimizar -- retorno alto,\nmas CAC elevado",
    "review":   "Testar -- potencial\nnao confirmado",
    "pause":    "Revisar ou pausar --\nbaixo retorno relativo",
}

_QUADRANT_COLORS = {
    "scale":    "#92D050",
    "optimize": "#FFEB9C",
    "review":   "#FFEB9C",
    "pause":    "#FF9999",
}


def assign_quadrant(
    x_value: float,
    y_value: float,
    x_median: float,
    y_median: float,
) -> Literal["scale", "optimize", "review", "pause"]:
    """Assign quadrant based on position relative to median X and Y."""
    high_y = y_value >= y_median
    low_x = x_value <= x_median
    if high_y and low_x:
        return "scale"
    if high_y and not low_x:
        return "optimize"
    if not high_y and low_x:
        return "review"
    return "pause"


def _build_matrix_points(
    cohort_series: list[CohortSeries],
    engagement: EngagementConfig,
    config: IcpConfig,
) -> list[BudgetMatrixPoint]:
    points = []
    for cs in cohort_series:
        cac = engagement.cac_by_channel.get(cs.channel)
        if config.nrr_healthy is not None:
            y_val = (cs.retention_m12 * 100) if cs.retention_m12 is not None else None
        else:
            y_val = cs.revenue_m12
        points.append(BudgetMatrixPoint(
            channel=cs.channel,
            x_value=cac,
            y_value=y_val,
        ))

    # Assign quadrants using medians of non-None values
    valid_x = [p.x_value for p in points if p.x_value is not None]
    valid_y = [p.y_value for p in points if p.y_value is not None]

    if valid_x and valid_y:
        import statistics
        x_med = statistics.median(valid_x)
        y_med = statistics.median(valid_y)
        for p in points:
            if p.x_value is not None and p.y_value is not None:
                p.quadrant = assign_quadrant(p.x_value, p.y_value, x_med, y_med)
                p.recommendation_text = _QUADRANT_TEXTS[p.quadrant]

    return points


def build(
    cohort_series: list[CohortSeries],
    engagement: EngagementConfig,
    config: IcpConfig,
    output_dir: Path,
) -> Path:
    """Build Entregavel 3: 1-page A4 landscape budget decision matrix PDF.

    Returns pdf_path.
    """
    points = _build_matrix_points(cohort_series, engagement, config)
    out_path = output_dir / "03_budget_matrix.pdf"
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_pdf import PdfPages
        from matplotlib.patches import FancyBboxPatch

        # A4 landscape: 297mm x 210mm at 96dpi
        fig, ax = plt.subplots(figsize=(11.69, 8.27))

        valid_pts = [p for p in points if p.x_value is not None and p.y_value is not None]
        invalid_pts = [p for p in points if p.x_value is None or p.y_value is None]

        if valid_pts:
            import statistics
            x_med = statistics.median([p.x_value for p in valid_pts])
            y_med = statistics.median([p.y_value for p in valid_pts])
        else:
            x_med = y_med = 1.0

        # Draw quadrant background fills
        x_all = [p.x_value for p in valid_pts] or [0, 1]
        y_all = [p.y_value for p in valid_pts] or [0, 1]
        x_min, x_max = min(x_all) * 0.5, max(x_all) * 1.5
        y_min, y_max = min(y_all) * 0.5, max(y_all) * 1.5

        quadrant_regions = [
            ("scale",    x_min,  y_med,  x_med,  y_max),
            ("optimize", x_med,  y_med,  x_max,  y_max),
            ("review",   x_min,  y_min,  x_med,  y_med),
            ("pause",    x_med,  y_min,  x_max,  y_med),
        ]
        for q, qx0, qy0, qx1, qy1 in quadrant_regions:
            rect = plt.Rectangle(
                (qx0, qy0), qx1 - qx0, qy1 - qy0,
                linewidth=0, facecolor=_QUADRANT_COLORS[q], alpha=0.25, zorder=0
            )
            ax.add_patch(rect)
            ax.text(
                (qx0 + qx1) / 2, (qy0 + qy1) / 2,
                _QUADRANT_TEXTS[q],
                ha="center", va="center", fontsize=8.5, color="gray",
                alpha=0.6, zorder=1
            )

        # Divider lines
        ax.axvline(x=x_med, color="gray", linestyle="--", linewidth=1.2, zorder=2)
        ax.axhline(y=y_med, color="gray", linestyle="--", linewidth=1.2, zorder=2)

        # Plot valid channels
        colors = plt.cm.tab10.colors
        for i, p in enumerate(valid_pts):
            color = colors[i % len(colors)]
            ax.scatter(p.x_value, p.y_value, s=120, color=color, zorder=5)
            ax.annotate(
                p.channel,
                (p.x_value, p.y_value),
                textcoords="offset points",
                xytext=(8, 4),
                fontsize=9,
                fontweight="bold",
                color=color,
                zorder=6,
            )

        # Plot channels with missing data as gray
        for p in invalid_pts:
            ax.text(
                0.05, 0.02,
                f"{p.channel}: dados insuficientes (CAC ou {config.matrix_y_axis_label} ausente)",
                transform=ax.transAxes,
                fontsize=7, color="gray",
            )

        ax.set_xlabel("CAC (R$)", fontsize=11)
        ax.set_ylabel(config.matrix_y_axis_label, fontsize=11)
        ax.set_title(
            f"Matriz de Decisao de Budget -- {config.icp_label}",
            fontsize=13, fontweight="bold", pad=12
        )
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)

        # ICP label watermark
        ax.text(
            0.99, 0.01, config.icp_label,
            transform=ax.transAxes,
            ha="right", va="bottom", fontsize=8, color="gray", alpha=0.5
        )

        fig.tight_layout()

        with PdfPages(str(out_path)) as pdf:
            pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

    except Exception as exc:
        # Graceful fallback: write a minimal text PDF via pandoc
        from .aquis002_pdf_utils import compile_pdf
        lines = [
            f"# Entregavel 3 -- Matriz de Decisao de Budget",
            f"",
            f"**ICP**: {config.icp_label}",
            f"",
            "| Canal | CAC (R$) | Y-Axis | Quadrante | Recomendacao |",
            "|---|---|---|---|---|",
        ]
        for p in points:
            lines.append(
                f"| {p.channel} | {p.x_value or 'n/d'} | {p.y_value or 'n/d'} "
                f"| {p.quadrant or 'n/d'} | {p.recommendation_text or 'n/d'} |"
            )
        md_path = out_path.with_suffix(".md")
        md_path.write_text("\n".join(lines), encoding="utf-8")
        compile_pdf(md_path, out_path)

    return out_path
