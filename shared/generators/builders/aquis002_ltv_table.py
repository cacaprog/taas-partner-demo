"""Entregavel 2 -- LTV & Payback XLSX and PDF builder for AQUIS-002."""

from __future__ import annotations

from pathlib import Path

from .aquis002_models import ChannelSummary, CohortSeries, EngagementConfig, IcpConfig
from .aquis002_pdf_utils import compile_pdf

_GREEN = "FF92D050"
_YELLOW = "FFFFEB9C"
_RED = "FFFF9999"
_GRAY = "FFD9D9D9"


def _ltv_color(ratio: float | None, healthy: float) -> str:
    if ratio is None:
        return _GRAY
    if ratio >= healthy:
        return _GREEN
    if ratio >= healthy * 0.67:
        return _YELLOW
    return _RED


def _nrr_color(nrr: float | None, healthy: float, excellent: float) -> str:
    if nrr is None:
        return _GRAY
    if nrr >= excellent:
        return _GREEN
    if nrr >= healthy:
        return _YELLOW
    return _RED


def build_xlsx(
    summaries: list[ChannelSummary],
    config: IcpConfig,
    out_path: Path,
) -> Path:
    """Write LTV & payback summary XLSX with conditional formatting."""
    import openpyxl
    from openpyxl.styles import PatternFill, Font, Alignment, numbers
    from openpyxl.utils import get_column_letter

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "LTV e Payback"

    # Header
    headers = ["Canal", "CAC (R$)", "LTV 12m (R$)", "LTV 24m (R$)", "Payback (meses)", "LTV:CAC"]
    include_nrr = config.nrr_healthy is not None
    if include_nrr:
        headers.append("NRR 12m (%)")

    bold = Font(bold=True)
    center = Alignment(horizontal="center")
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = bold
        cell.alignment = center

    brl_fmt = 'R$ #,##0.00'
    pct_fmt = '0.0%'

    for row_idx, s in enumerate(summaries, 2):
        ws.cell(row=row_idx, column=1, value=s.channel)

        cac_cell = ws.cell(row=row_idx, column=2, value=s.cac_brl)
        if s.cac_brl is not None:
            cac_cell.number_format = brl_fmt

        ltv12_cell = ws.cell(row=row_idx, column=3, value=s.ltv_12m_brl)
        if s.ltv_12m_brl is not None:
            ltv12_cell.number_format = brl_fmt

        ltv24_cell = ws.cell(row=row_idx, column=4, value=s.ltv_24m_brl)
        if s.ltv_24m_brl is not None:
            ltv24_cell.number_format = brl_fmt

        payback_val = None if s.is_insufficient else s.payback_months
        if s.is_insufficient or payback_val is None:
            ws.cell(row=row_idx, column=5, value="n/d")
        else:
            pb_cell = ws.cell(row=row_idx, column=5, value=round(payback_val, 1))
            pb_cell.number_format = '0.0'

        # LTV:CAC — formula if both values present, else n/d
        if s.cac_brl and s.ltv_12m_brl and not s.is_insufficient:
            ltv_cac_col = get_column_letter(3)
            cac_col = get_column_letter(2)
            ratio_cell = ws.cell(row=row_idx, column=6,
                                 value=f"={ltv_cac_col}{row_idx}/{cac_col}{row_idx}")
            ratio_cell.number_format = '0.00"x"'
            ratio_cell.fill = PatternFill("solid", fgColor=_ltv_color(
                s.ltv_cac_ratio, config.ltv_cac_healthy_ratio
            ))
        else:
            ws.cell(row=row_idx, column=6, value="n/d")

        if include_nrr:
            nrr_cell = ws.cell(row=row_idx, column=7,
                               value=s.nrr_12m if s.nrr_12m is not None else "n/d")
            if s.nrr_12m is not None:
                nrr_cell.number_format = pct_fmt
                nrr_cell.fill = PatternFill("solid", fgColor=_nrr_color(
                    s.nrr_12m,
                    config.nrr_healthy or 1.0,
                    config.nrr_excellent or 1.1,
                ))

    # Auto-width
    for col in ws.columns:
        max_len = max((len(str(c.value or "")) for c in col), default=10)
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(max_len + 2, 25)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(out_path))
    return out_path


def build_pdf(
    summaries: list[ChannelSummary],
    config: IcpConfig,
    out_path: Path,
) -> Path:
    """Render LTV & payback table + benchmark box to PDF via pandoc."""
    include_nrr = config.nrr_healthy is not None

    def fmt_brl(v: float | None) -> str:
        return f"R$ {v:,.2f}" if v is not None else "n/d"

    def fmt_pct(v: float | None) -> str:
        return f"{v:.1%}" if v is not None else "n/d"

    def fmt_ratio(v: float | None) -> str:
        return f"{v:.2f}x" if v is not None else "n/d"

    def fmt_payback(s: ChannelSummary) -> str:
        if s.is_insufficient or s.payback_months is None:
            return "n/d"
        return f"{s.payback_months:.1f}"

    lines = [
        "# Entregavel 2 -- Analise de LTV e Payback por Canal",
        "",
        f"**ICP**: {config.icp_label}",
        "",
    ]

    if include_nrr:
        lines += [
            "| Canal | CAC (R$) | LTV 12m (R$) | LTV 24m (R$) | NRR 12m | Payback (meses) | LTV:CAC |",
            "|---|---|---|---|---|---|---|",
        ]
        for s in summaries:
            lines.append(
                f"| {s.channel} | {fmt_brl(s.cac_brl)} | {fmt_brl(s.ltv_12m_brl)} "
                f"| {fmt_brl(s.ltv_24m_brl)} | {fmt_pct(s.nrr_12m)} "
                f"| {fmt_payback(s)} | {fmt_ratio(s.ltv_cac_ratio)} |"
            )
    else:
        lines += [
            "| Canal | CAC (R$) | LTV 12m (R$) | LTV 24m (R$) | Payback (meses) | LTV:CAC |",
            "|---|---|---|---|---|---|",
        ]
        for s in summaries:
            lines.append(
                f"| {s.channel} | {fmt_brl(s.cac_brl)} | {fmt_brl(s.ltv_12m_brl)} "
                f"| {fmt_brl(s.ltv_24m_brl)} | {fmt_payback(s)} | {fmt_ratio(s.ltv_cac_ratio)} |"
            )

    lines += ["", "---", "", config.benchmark_box_text]

    md_content = "\n".join(lines)
    md_path = out_path.with_suffix(".md")
    md_path.write_text(md_content, encoding="utf-8")
    compile_pdf(md_path, out_path)
    return out_path


def _derive_summaries(
    cohort_series: list[CohortSeries],
    engagement: EngagementConfig,
    config: IcpConfig,
) -> list[ChannelSummary]:
    """Derive ChannelSummary list from CohortSeries + EngagementConfig.cac_by_channel."""
    summaries = []
    for cs in cohort_series:
        cac = engagement.cac_by_channel.get(cs.channel)
        ltv_12m = cs.revenue_m12
        # Extrapolate LTV-24m as 1.6x LTV-12m (simple linear projection)
        ltv_24m = (ltv_12m * 1.6) if ltv_12m is not None else None

        payback = None
        if cac and ltv_12m and ltv_12m > 0:
            payback = cac / (ltv_12m / 12)

        ltv_cac = None
        if cac and cac > 0 and ltv_12m is not None:
            ltv_cac = ltv_12m / cac

        summaries.append(ChannelSummary(
            channel=cs.channel,
            cac_brl=cac,
            ltv_12m_brl=ltv_12m,
            ltv_24m_brl=ltv_24m,
            payback_months=payback,
            ltv_cac_ratio=ltv_cac,
            nrr_12m=cs.retention_m12 if config.nrr_healthy is not None else None,
            is_insufficient=not cs.has_sufficient_data,
        ))
    return summaries


def build(
    cohort_series: list[CohortSeries],
    engagement: EngagementConfig,
    config: IcpConfig,
    output_dir: Path,
) -> tuple[Path, Path]:
    """Build Entregavel 2: LTV & payback XLSX and PDF.

    Returns (xlsx_path, pdf_path).
    """
    summaries = _derive_summaries(cohort_series, engagement, config)
    output_dir.mkdir(parents=True, exist_ok=True)
    xlsx_path = build_xlsx(summaries, config, output_dir / "02_ltv_payback.xlsx")
    pdf_path = build_pdf(summaries, config, output_dir / "02_ltv_payback.pdf")
    return xlsx_path, pdf_path
