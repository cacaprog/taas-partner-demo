"""Entregavel 1 -- Cohort Curves XLSX and PDF builder for AQUIS-002."""

from __future__ import annotations

import tempfile
from pathlib import Path

from .aquis002_models import CohortSeries, IcpConfig, InsufficientChannelDataError
from .aquis002_pdf_utils import compile_pdf

_WINDOWS = ["m1", "m3", "m6", "m12"]
_WINDOW_LABELS = {"m1": "M1 (D30)", "m3": "M3 (D90)", "m6": "M6 (D180)", "m12": "M12 (D365)"}
_INSUF_FILL = "FFFF9999"  # light red


def build_xlsx(
    cohort_series: list[CohortSeries],
    config: IcpConfig,
    out_path: Path,
) -> Path:
    """Write 3-sheet XLSX: Dados, Retencao (chart), Receita (chart)."""
    import openpyxl
    from openpyxl.chart import BarChart, Reference
    from openpyxl.styles import PatternFill, Font, Alignment
    from openpyxl.utils import get_column_letter

    wb = openpyxl.Workbook()

    # ── Sheet 1: Dados ───────────────────────────────────────────────────────
    ws_data = wb.active
    ws_data.title = "Dados"

    header = ["Canal", "N Clientes"]
    for w in _WINDOWS:
        header.append(f"Retencao {_WINDOW_LABELS[w]}")
    for w in _WINDOWS:
        header.append(f"{config.cohort_metric_label} {_WINDOW_LABELS[w]}")
    header.append("Dados Suficientes?")

    bold = Font(bold=True)
    for col, h in enumerate(header, 1):
        cell = ws_data.cell(row=1, column=col, value=h)
        cell.font = bold
        cell.alignment = Alignment(horizontal="center")

    insuf_fill = PatternFill("solid", fgColor=_INSUF_FILL)

    for row_idx, cs in enumerate(cohort_series, 2):
        ws_data.cell(row=row_idx, column=1, value=cs.channel)
        ws_data.cell(row=row_idx, column=2, value=cs.n_customers)
        for col_offset, w in enumerate(_WINDOWS):
            ret_val = getattr(cs, f"retention_{w}")
            cell = ws_data.cell(row=row_idx, column=3 + col_offset, value=ret_val)
            if not cs.has_sufficient_data:
                cell.fill = insuf_fill
        for col_offset, w in enumerate(_WINDOWS):
            rev_val = getattr(cs, f"revenue_{w}")
            cell = ws_data.cell(row=row_idx, column=7 + col_offset, value=rev_val)
            if not cs.has_sufficient_data:
                cell.fill = insuf_fill
        suf_cell = ws_data.cell(row=row_idx, column=11, value="Sim" if cs.has_sufficient_data else "Nao - dados insuficientes")
        if not cs.has_sufficient_data:
            suf_cell.fill = insuf_fill

    # Auto-width
    for col in ws_data.columns:
        max_len = max((len(str(c.value or "")) for c in col), default=10)
        ws_data.column_dimensions[get_column_letter(col[0].column)].width = min(max_len + 2, 30)

    n_channels = len(cohort_series)

    # ── Sheet 2: Retencao chart ──────────────────────────────────────────────
    ws_ret = wb.create_sheet("Retencao")
    ws_ret.append(["Canal"] + [_WINDOW_LABELS[w] for w in _WINDOWS])
    for cs in cohort_series:
        ws_ret.append([
            cs.channel,
            cs.retention_m1,
            cs.retention_m3,
            cs.retention_m6,
            cs.retention_m12,
        ])

    chart_ret = BarChart()
    chart_ret.type = "col"
    chart_ret.title = "Taxa de Retencao por Canal e Janela Temporal"
    chart_ret.y_axis.title = "Taxa de Retencao (%)"
    chart_ret.x_axis.title = "Canal de Aquisicao"
    chart_ret.style = 10
    chart_ret.width = 20
    chart_ret.height = 14

    data_ret = Reference(ws_ret, min_col=2, max_col=5, min_row=1, max_row=1 + n_channels)
    cats_ret = Reference(ws_ret, min_col=1, min_row=2, max_row=1 + n_channels)
    chart_ret.add_data(data_ret, titles_from_data=True)
    chart_ret.set_categories(cats_ret)
    ws_ret.add_chart(chart_ret, "A" + str(n_channels + 4))

    # ── Sheet 3: Receita chart ───────────────────────────────────────────────
    ws_rev = wb.create_sheet("Receita")
    ws_rev.append(["Canal"] + [_WINDOW_LABELS[w] for w in _WINDOWS])
    for cs in cohort_series:
        ws_rev.append([
            cs.channel,
            cs.revenue_m1,
            cs.revenue_m3,
            cs.revenue_m6,
            cs.revenue_m12,
        ])

    chart_rev = BarChart()
    chart_rev.type = "col"
    chart_rev.title = f"{config.cohort_metric_label} por Canal e Janela Temporal"
    chart_rev.y_axis.title = config.cohort_metric_label
    chart_rev.x_axis.title = "Canal de Aquisicao"
    chart_rev.style = 10
    chart_rev.width = 20
    chart_rev.height = 14

    data_rev = Reference(ws_rev, min_col=2, max_col=5, min_row=1, max_row=1 + n_channels)
    cats_rev = Reference(ws_rev, min_col=1, min_row=2, max_row=1 + n_channels)
    chart_rev.add_data(data_rev, titles_from_data=True)
    chart_rev.set_categories(cats_rev)
    ws_rev.add_chart(chart_rev, "A" + str(n_channels + 4))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(out_path))
    return out_path


def build_pdf(
    cohort_series: list[CohortSeries],
    config: IcpConfig,
    out_path: Path,
) -> Path:
    """Render retention and revenue charts as a PDF via matplotlib + pandoc."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import io, base64
    except ImportError:
        # Fallback: write Markdown table only
        _write_md_fallback(cohort_series, config, out_path)
        return out_path

    channels = [cs.channel for cs in cohort_series]
    windows = _WINDOWS
    window_labels = [_WINDOW_LABELS[w] for w in windows]

    # Retention chart
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    ax = axes[0]
    x = range(len(windows))
    width = 0.8 / max(len(channels), 1)
    for i, cs in enumerate(cohort_series):
        vals = [getattr(cs, f"retention_{w}") or 0 for w in windows]
        label = cs.channel if cs.has_sufficient_data else f"{cs.channel} (insuf.)"
        ax.bar([xi + i * width for xi in x], vals, width=width, label=label, alpha=0.85)
    ax.set_xticks([xi + width * len(channels) / 2 for xi in x])
    ax.set_xticklabels(window_labels, rotation=15, ha="right")
    ax.set_ylabel("Taxa de Retencao")
    ax.set_title("Retencao por Canal")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.legend(fontsize=8)

    # Revenue/MRR chart
    ax2 = axes[1]
    for i, cs in enumerate(cohort_series):
        vals = [getattr(cs, f"revenue_{w}") or 0 for w in windows]
        label = cs.channel if cs.has_sufficient_data else f"{cs.channel} (insuf.)"
        ax2.bar([xi + i * width for xi in x], vals, width=width, label=label, alpha=0.85)
    ax2.set_xticks([xi + width * len(channels) / 2 for xi in x])
    ax2.set_xticklabels(window_labels, rotation=15, ha="right")
    ax2.set_ylabel(config.cohort_metric_label)
    ax2.set_title(config.cohort_metric_label + " por Canal")
    ax2.legend(fontsize=8)

    fig.tight_layout()

    img_dir = out_path.parent / "_img_tmp"
    img_dir.mkdir(exist_ok=True)
    chart_path = img_dir / "cohort_curves.png"
    fig.savefig(str(chart_path), dpi=120, bbox_inches="tight")
    plt.close(fig)

    md_lines = [
        f"# Entregavel 1 -- Curvas de Cohort por Canal",
        f"",
        f"**ICP**: {config.icp_label}",
        f"",
        f"![Curvas de Retencao e {config.cohort_metric_label}]({chart_path})",
        f"",
        "## Dados por Canal",
        "",
        "| Canal | N | Ret M1 | Ret M3 | Ret M6 | Ret M12 |",
        "|---|---|---|---|---|---|",
    ]
    for cs in cohort_series:
        def fmt_pct(v: float | None) -> str:
            return f"{v:.1%}" if v is not None else "n/d"
        flag = " *(dados insuficientes)*" if not cs.has_sufficient_data else ""
        md_lines.append(
            f"| {cs.channel}{flag} | {cs.n_customers} "
            f"| {fmt_pct(cs.retention_m1)} | {fmt_pct(cs.retention_m3)} "
            f"| {fmt_pct(cs.retention_m6)} | {fmt_pct(cs.retention_m12)} |"
        )

    md_content = "\n".join(md_lines)
    md_path = out_path.with_suffix(".md")
    md_path.write_text(md_content, encoding="utf-8")

    compile_pdf(md_path, out_path)

    # Clean up temp images
    for f in img_dir.glob("*"):
        f.unlink(missing_ok=True)
    img_dir.rmdir()

    return out_path


def _write_md_fallback(
    cohort_series: list[CohortSeries],
    config: IcpConfig,
    out_path: Path,
) -> None:
    lines = [
        f"# Entregavel 1 -- Curvas de Cohort por Canal",
        f"",
        f"**ICP**: {config.icp_label}",
        f"",
        "| Canal | N | Ret M1 | Ret M3 | Ret M6 | Ret M12 |",
        "|---|---|---|---|---|---|",
    ]
    for cs in cohort_series:
        def fmt_pct(v: float | None) -> str:
            return f"{v:.1%}" if v is not None else "n/d"
        flag = " (dados insuf.)" if not cs.has_sufficient_data else ""
        lines.append(
            f"| {cs.channel}{flag} | {cs.n_customers} "
            f"| {fmt_pct(cs.retention_m1)} | {fmt_pct(cs.retention_m3)} "
            f"| {fmt_pct(cs.retention_m6)} | {fmt_pct(cs.retention_m12)} |"
        )
    md_path = out_path.with_suffix(".md")
    md_path.write_text("\n".join(lines), encoding="utf-8")
    compile_pdf(md_path, out_path)


def build(
    cohort_series: list[CohortSeries],
    config: IcpConfig,
    output_dir: Path,
) -> tuple[Path, Path]:
    """Build Entregavel 1: cohort curves XLSX and PDF.

    Raises InsufficientChannelDataError if fewer than 3 channels have sufficient data.
    Returns (xlsx_path, pdf_path).
    """
    sufficient = [cs for cs in cohort_series if cs.has_sufficient_data]
    if len(sufficient) < 3:
        raise InsufficientChannelDataError(
            f"Only {len(sufficient)} channel(s) have sufficient cohort data (need >= 3). "
            f"Channels flagged insufficient: "
            f"{[cs.channel for cs in cohort_series if not cs.has_sufficient_data]}"
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    xlsx_path = build_xlsx(cohort_series, config, output_dir / "01_cohort_curves.xlsx")
    pdf_path = build_pdf(cohort_series, config, output_dir / "01_cohort_curves.pdf")
    return xlsx_path, pdf_path
