"""Entregavel 5 -- Handoff Session Deck PPTX and PDF builder for AQUIS-002."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from .aquis002_models import EngagementConfig, IcpConfig

_AGENDA = [
    ("Abertura", "10 min", "Apresentacao dos objetivos e estrutura da sessao"),
    ("Resultados -- Curvas de Cohort", "15 min", "Retencao e receita acumulada por canal de aquisicao"),
    ("Resultados -- LTV e Payback", "15 min", "LTV em 12 e 24 meses, payback period e LTV:CAC por canal"),
    ("Matriz de Decisao de Budget", "10 min", "Classificacao dos canais nos quatro quadrantes"),
    ("Recomendacoes e Proximos Passos", "20 min", "Recomendacoes de alocacao de budget e acoes imediatas"),
    ("Q&A", "5 min", "Perguntas e encerramento"),
]


def build_pptx(
    engagement: EngagementConfig,
    config: IcpConfig,
    out_path: Path,
) -> Path:
    """Build handoff session deck PPTX with 6 pre-built agenda sections."""
    try:
        from pptx import Presentation
        from pptx.util import Inches, Pt, Emu
        from pptx.dml.color import RGBColor
        from pptx.enum.text import PP_ALIGN

        prs = Presentation()
        prs.slide_width = Inches(13.33)
        prs.slide_height = Inches(7.5)

        blank_layout = prs.slide_layouts[6]

        _DARK = RGBColor(0x1A, 0x1A, 0x2E)
        _ACCENT = RGBColor(0x00, 0xAA, 0x8D)
        _WHITE = RGBColor(0xFF, 0xFF, 0xFF)
        _GRAY = RGBColor(0xAA, 0xAA, 0xAA)

        def add_textbox(slide, text, left, top, width, height, font_size=18,
                        bold=False, color=_WHITE, align=PP_ALIGN.LEFT):
            txb = slide.shapes.add_textbox(
                Inches(left), Inches(top), Inches(width), Inches(height)
            )
            tf = txb.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = align
            run = p.add_run()
            run.text = text
            run.font.size = Pt(font_size)
            run.font.bold = bold
            run.font.color.rgb = color
            return txb

        def add_background(slide, color=_DARK):
            bg = slide.background
            fill = bg.fill
            fill.solid()
            fill.fore_color.rgb = color

        def add_footer(slide, client: str, date: str, icp: str):
            footer_text = f"{client}  |  {date}  |  {icp}"
            add_textbox(slide, footer_text, 0.3, 7.1, 12.7, 0.35,
                        font_size=9, color=_GRAY, align=PP_ALIGN.CENTER)

        # ── Slide 1: Cover ───────────────────────────────────────────────────
        slide1 = prs.slides.add_slide(blank_layout)
        add_background(slide1, _DARK)
        add_textbox(slide1, "AQUIS-002", 1.0, 0.8, 11.3, 0.6,
                    font_size=14, color=_ACCENT)
        add_textbox(slide1, "Cohort Analysis por Canal de Aquisicao",
                    1.0, 1.4, 11.3, 1.2, font_size=32, bold=True)
        add_textbox(slide1, engagement.client_label,
                    1.0, 2.9, 11.3, 0.6, font_size=22, color=_ACCENT, bold=True)
        add_textbox(slide1, f"Sessao de Handoff  |  {engagement.engagement_date}  |  {config.icp_label}",
                    1.0, 3.6, 11.3, 0.5, font_size=14, color=_GRAY)
        add_textbox(slide1, f"Analista: {engagement.analyst}",
                    1.0, 4.2, 11.3, 0.4, font_size=12, color=_GRAY)

        # ── Slides 2-7: Agenda sections ──────────────────────────────────────
        for section, duration, description in _AGENDA:
            slide = prs.slides.add_slide(blank_layout)
            add_background(slide, _DARK)

            # Accent bar
            bar = slide.shapes.add_shape(
                1,  # MSO_SHAPE_TYPE.RECTANGLE
                Inches(0), Inches(0), Inches(0.15), Inches(7.5)
            )
            bar.fill.solid()
            bar.fill.fore_color.rgb = _ACCENT
            bar.line.fill.background()

            # Duration chip
            add_textbox(slide, duration, 10.5, 0.4, 2.5, 0.5,
                        font_size=13, color=_ACCENT, align=PP_ALIGN.RIGHT)

            # Section title
            add_textbox(slide, section, 0.5, 0.4, 10.0, 1.0,
                        font_size=28, bold=True)

            # Description
            add_textbox(slide, description, 0.5, 1.5, 12.3, 0.8,
                        font_size=16, color=_GRAY)

            # Placeholder content area
            add_textbox(
                slide,
                "[Inserir conteudo da secao: " + section + "]",
                0.5, 2.5, 12.3, 3.5,
                font_size=13, color=RGBColor(0x55, 0x55, 0x55),
            )

            add_footer(slide, engagement.client_label, engagement.engagement_date, config.icp_label)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        prs.save(str(out_path))
        return out_path

    except ImportError:
        # python-pptx not available -- write a placeholder file
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(b"")
        print(f"  [WARN] python-pptx not available -- empty PPTX placeholder at {out_path}")
        return out_path


def build_pdf(pptx_path: Path, out_path: Path) -> Path:
    """Export PPTX to PDF via LibreOffice headless (graceful degradation)."""
    if shutil.which("soffice"):
        result = subprocess.run(
            [
                "soffice", "--headless", "--convert-to", "pdf",
                "--outdir", str(out_path.parent),
                str(pptx_path),
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        # LibreOffice writes <stem>.pdf in --outdir; rename if needed
        auto_pdf = out_path.parent / (pptx_path.stem + ".pdf")
        if auto_pdf.exists() and auto_pdf != out_path:
            auto_pdf.rename(out_path)
        if result.returncode == 0 and out_path.exists():
            return out_path
        print(f"  [WARN] LibreOffice conversion failed: {result.stderr[:200]}")
    else:
        print("  [WARN] soffice not found -- creating PDF placeholder")

    # Fallback: minimal PDF placeholder via pandoc
    from .aquis002_pdf_utils import compile_pdf
    placeholder_md = out_path.with_name("_deck_placeholder.md")
    placeholder_md.write_text(
        f"# Entregavel 5 -- Handoff Session Deck\n\n"
        f"Arquivo PPTX gerado em: {pptx_path.name}\n\n"
        f"Use o arquivo .pptx para a sessao de handoff.\n",
        encoding="utf-8",
    )
    compile_pdf(placeholder_md, out_path)
    placeholder_md.unlink(missing_ok=True)
    return out_path


def build(
    engagement: EngagementConfig,
    config: IcpConfig,
    output_dir: Path,
) -> tuple[Path, Path]:
    """Build Entregavel 5: handoff deck PPTX and PDF export.

    Returns (pptx_path, pdf_path).
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    pptx_path = build_pptx(engagement, config, output_dir / "05_handoff_deck.pptx")
    pdf_path = build_pdf(pptx_path, output_dir / "05_handoff_deck.pdf")
    return pptx_path, pdf_path
