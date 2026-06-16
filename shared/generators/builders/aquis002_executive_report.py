"""Entregavel 4 -- Executive Report PDF builder for AQUIS-002."""

from __future__ import annotations

from pathlib import Path

from .aquis002_models import (
    ChannelSummary,
    EngagementConfig,
    ExceptionFlags,
    IcpConfig,
)
from .aquis002_pdf_utils import compile_pdf, count_pages


def build(
    engagement: EngagementConfig,
    channel_summaries: list[ChannelSummary],
    exception_flags: ExceptionFlags,
    config: IcpConfig,
    output_dir: Path,
    strict_page_limit: bool = False,
) -> Path:
    """Build Entregavel 4: executive report PDF (max 15 pages).

    Returns pdf_path.
    """
    template_path = config.report_template_path
    if not template_path.exists():
        raise FileNotFoundError(f"Report template not found: {template_path}")

    template = template_path.read_text(encoding="utf-8")

    # Derive top channel insight
    sufficient = [s for s in channel_summaries if not s.is_insufficient]
    if sufficient:
        best = max(sufficient, key=lambda s: s.ltv_12m_brl or 0)
        top_insight = (
            f"O canal **{best.channel}** apresenta o maior LTV em 12 meses "
            f"({'R$ {:,.2f}'.format(best.ltv_12m_brl) if best.ltv_12m_brl else 'n/d'})"
        )
    else:
        top_insight = "Dados insuficientes para identificar canal de melhor LTV."

    # Build recommendations block
    recs = _build_recommendations(channel_summaries, exception_flags)

    # UTM / channel coverage display
    utm_cov = (
        f"{engagement.utm_coverage_pct:.0%}"
        if engagement.utm_coverage_pct is not None
        else "nao informada"
    )

    substitutions = {
        "{{CLIENT_LABEL}}": engagement.client_label,
        "{{ENGAGEMENT_DATE}}": engagement.engagement_date,
        "{{ANALYST}}": engagement.analyst,
        "{{N_CHANNELS}}": str(len(channel_summaries)),
        "{{TOP_CHANNEL_INSIGHT}}": top_insight,
        "{{UTM_COVERAGE}}": utm_cov,
        "{{RECOMMENDATIONS}}": recs,
        "{{EXCEPTION_91}}": config.exception_91_text if exception_flags.utm_coverage_low else "",
        "{{EXCEPTION_92}}": config.exception_92_text if exception_flags.all_channels_ltv_below_cac else "",
    }

    rendered = template
    for token, value in substitutions.items():
        rendered = rendered.replace(token, value)

    # Clean up double-blank lines that appear when both exception texts are empty
    while "\n\n\n" in rendered:
        rendered = rendered.replace("\n\n\n", "\n\n")

    output_dir.mkdir(parents=True, exist_ok=True)
    md_path = output_dir / "04_executive_report.md"
    pdf_path = output_dir / "04_executive_report.pdf"

    md_path.write_text(rendered, encoding="utf-8")
    success = compile_pdf(md_path, pdf_path)

    if success:
        pages = count_pages(pdf_path)
        if pages is not None and pages > 15:
            msg = (
                f"Entregavel 4 has {pages} pages (limit: 15). "
                "Consider condensing the Recomendacoes or Metodologia sections."
            )
            if strict_page_limit:
                raise RuntimeError(msg)
            print(f"  [WARN] {msg}")

    return pdf_path


def _build_recommendations(
    summaries: list[ChannelSummary],
    flags: ExceptionFlags,
) -> str:
    sufficient = [s for s in summaries if not s.is_insufficient]
    if not sufficient:
        return (
            "- Dados insuficientes para gerar recomendacoes quantitativas. "
            "Verificar cobertura de UTM e historico de cohorts."
        )

    sorted_by_ltv = sorted(sufficient, key=lambda s: s.ltv_12m_brl or 0, reverse=True)
    lines = []

    if flags.all_channels_ltv_below_cac:
        lines.append(
            "- **Prioridade 1**: LTV < CAC em todos os canais. "
            "Recomendar RETEN-001 antes de qualquer realocacao de budget de aquisicao."
        )
        return "\n".join(lines)

    top = sorted_by_ltv[0]
    bottom = sorted_by_ltv[-1] if len(sorted_by_ltv) > 1 else None

    lines.append(
        f"- **Aumentar investimento**: {top.channel} -- maior LTV em 12 meses "
        f"({'R$ {:,.2f}'.format(top.ltv_12m_brl) if top.ltv_12m_brl else 'n/d'}). "
        f"LTV:CAC = {'%.2fx' % top.ltv_cac_ratio if top.ltv_cac_ratio else 'n/d'}."
    )

    if bottom and bottom.channel != top.channel:
        lines.append(
            f"- **Revisar ou pausar**: {bottom.channel} -- menor LTV em 12 meses "
            f"({'R$ {:,.2f}'.format(bottom.ltv_12m_brl) if bottom.ltv_12m_brl else 'n/d'}). "
            f"LTV:CAC = {'%.2fx' % bottom.ltv_cac_ratio if bottom.ltv_cac_ratio else 'n/d'}."
        )

    if len(sorted_by_ltv) > 2:
        lines.append(
            f"- **Monitorar**: {', '.join(s.channel for s in sorted_by_ltv[1:-1])} -- "
            "desempenho intermediario. Revisar apos 2 trimestres."
        )

    lines.append(
        "- Proximos passos: definir aumento de orcamento para canal de melhor LTV "
        "no proximo trimestre; A/B test de criativo com controle de LTV aos 90 dias."
    )

    return "\n".join(lines)
