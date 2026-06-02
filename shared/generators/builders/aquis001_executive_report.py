"""AQUIS-001 Entregavel 4 -- Executive Report PDF (<=10 pages)."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from shared.generators.builders.aquis001_models import EngagementConfig, VerticalConfig
from shared.generators.builders.aquis002_pdf_utils import compile_pdf, count_pages

_TIER_ORDER = ["hot", "warm", "nurture", "suppress"]
_TIER_COLORS = {
    "hot":      "#d62728",
    "warm":     "#ff7f0e",
    "nurture":  "#2ca02c",
    "suppress": "#7f7f7f",
}

_SLA_LABELS = {
    "hot":      "Contato em ate 2 horas",
    "warm":     "Contato em ate 24 horas",
    "nurture":  "Fluxo automatizado",
    "suppress": "Nenhuma acao ativa",
}

_EXCEPTION_91 = (
    "\n> **Nota de Excecao -- Base de conversao insuficiente**: a base historica contem menos de 100 "
    "leads convertidos, o que limita o poder preditivo do modelo. Os resultados devem ser interpretados "
    "com cautela. Recomenda-se re-analise apos acumulacao de mais dados (prazo: 3-6 meses).\n"
)

_BLOCKED_IMPACT_TEMPLATE = """\
## Resultado da Analise de Qualidade

O modelo nao atingiu o threshold minimo de qualidade (AUC-ROC obtido: **{auc:.4f}** | minimo exigido: **{threshold:.2f}**).

Apresentar projecoes de impacto com base em um modelo sem poder preditivo confiavel seria enganoso. As secoes de Gap de Conversao e Impacto em MRR nao sao geradas neste relatorio.

**Protocolo 9.1 — opcoes recomendadas:**

1. **Scoring por regras** (entrega em 3-5 dias): substituir o modelo ML por regras derivadas dos criterios de ICP declarados no onboarding (cargo, porte, canal de origem). Operacionalmente utilizavel pelo SDR imediatamente, sem dependencia de poder estatistico.

2. **Re-analise em 3-6 meses**: acumular mais leads convertidos na base historica para aumentar o poder preditivo. O threshold exige AUC-ROC >= {threshold:.2f}; a base atual nao sustenta esse nivel de separabilidade.

*A Conectivo entrara em contato para alinhar qual caminho faz mais sentido para o seu momento atual.*\
"""


def _build_impact_section(
    gate_pass: bool,
    auc: float,
    threshold: float,
    hot_count: int,
    warm_count: int,
    conversion_delta_pct: str,
    impact_label: str,
    avg_deal_value: float,
    is_saas: bool,
) -> str:
    if not gate_pass:
        return _BLOCKED_IMPACT_TEMPLATE.format(auc=auc, threshold=threshold)

    if is_saas:
        return (
            f"## Gap de Conversao\n\n"
            f"Com a base atual de **{hot_count} leads Hot** e **{warm_count} leads Warm** identificados pelo modelo, "
            f"o time comercial pode concentrar 100% do esforco de SDR nos leads com maior probabilidade de conversao "
            f"-- sem aumentar headcount.\n\n"
            f"**Impacto estimado**: ao priorizar Hot e Warm antes dos demais, a taxa de conversao MQL->SQL deve "
            f"aumentar {conversion_delta_pct}% com o mesmo time atual.\n\n"
            f"---\n\n"
            f"## Impacto em MRR\n\n"
            f"Considerando os **{hot_count} leads Hot** identificados, o ticket medio do segmento e uma taxa de "
            f"conversao incremental de {conversion_delta_pct}%:\n\n"
            f"> **MRR adicional estimado: {impact_label}**\n\n"
            f"*Nota: estimativa baseada em benchmarks do setor (ACV medio de R$ {avg_deal_value:,.0f} para B2B SaaS "
            f"brasileiro no segmento SMB-MidMarket). O valor real depende da taxa de conversao historica especifica "
            f"do cliente e do ciclo de venda.*"
        )
    else:
        return (
            f"## Gap de Conversao\n\n"
            f"Com **{hot_count} leads Hot** e **{warm_count} leads Warm** identificados, o responsavel pelo clube "
            f"pode concentrar os esforcos de comunicacao nos leads com maior probabilidade de assinar -- sem "
            f"aumentar o budget de ESP.\n\n"
            f"**Impacto estimado**: ao priorizar Hot e Warm, a taxa de conversao lead->assinante deve aumentar "
            f"{conversion_delta_pct}% com o mesmo time e budget atuais.\n\n"
            f"---\n\n"
            f"## Impacto em Receita de Assinaturas\n\n"
            f"Considerando os **{hot_count} leads Hot** identificados, o LTV medio de assinante e a taxa de "
            f"conversao incremental estimada:\n\n"
            f"> **Receita adicional estimada: {impact_label}**\n\n"
            f"*Nota: estimativa baseada em LTV medio de assinante e taxa de conversao observada no mercado de "
            f"clubes de assinatura brasileiro (referencia: R$ {avg_deal_value:,.0f} de LTV por assinante nos "
            f"primeiros 6 meses). O valor real depende do ticket medio e do ciclo de conversao especifico deste clube.*"
        )

def _render_tier_chart(tier_counts: "pd.Series", total_leads: int, output_dir: Path) -> Path | None:
    """Render vertical bar chart of lead tier distribution. Returns PNG path."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        tiers  = _TIER_ORDER
        counts = [int(tier_counts.get(t, 0)) for t in tiers]
        colors = [_TIER_COLORS[t] for t in tiers]
        pcts   = [c / total_leads * 100 if total_leads > 0 else 0 for c in counts]
        labels = [t.capitalize() for t in tiers]

        fig, ax = plt.subplots(figsize=(6, 3.5))
        bars = ax.bar(labels, counts, color=colors, edgecolor="white", width=0.55)
        ax.set_ylabel("Numero de Leads", fontsize=9)
        ax.set_title("Distribuicao de Leads por Priority Tier", fontsize=11, fontweight="bold")
        ax.tick_params(axis="both", labelsize=9)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        for bar, cnt, pct in zip(bars, counts, pcts):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + total_leads * 0.005,
                f"{cnt}\n({pct:.1f}%)",
                ha="center", va="bottom", fontsize=8, color="#333333",
            )

        ax.set_ylim(0, max(counts) * 1.20 if counts else 1)
        plt.tight_layout()
        png_path = output_dir / "04_tier_distribution.png"
        fig.savefig(png_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        return png_path
    except Exception as e:
        print(f"  [WARN] Could not render tier distribution chart: {e}")
        return None


_FALLBACK_TEMPLATE = """# Relatorio Executivo -- AQUIS-001: Lead Scoring

**Cliente**: {{CLIENT_LABEL}} | **Data**: {{ENGAGEMENT_DATE}} | **Analista**: {{ANALYST}}

---

## Performance do Modelo

| Metrica | Valor | Gate |
|---------|-------|------|
| AUC-ROC | {{AUC_ROC}} | {{GATE_PASS}} |
| Precision@Top20% | {{PRECISION_TOP20}} | -- |
| Lift Decile 1 | {{LIFT_D1}} | -- |

## Distribuicao de Tiers

{{TIER_DISTRIBUTION_TABLE}}

## Impacto Estimado

**Leads Hot**: {{HOT_COUNT}} | **Leads Warm**: {{WARM_COUNT}}

Impacto estimado (benchmarks do setor): **{{MRR_IMPACT_ESTIMATE}}**

{{EXCEPTION_91}}

{{EXCEPTION_92}}

---

*Declaracao LGPD: esta analise foi realizada em conformidade com a LGPD (Lei 13.709/2018).
Nenhum dado pessoal identificavel consta neste documento.*
"""


def build(
    config: EngagementConfig,
    vconfig: VerticalConfig,
    case_root: Path,
    output_dir: Path,
) -> tuple[Path, Path | None, bool]:
    """Build Executive Report Markdown and PDF (Entregavel 4).

    Returns (md_path, pdf_path, gate_pass).
    """
    metrics_path = case_root / "qa" / "aquis001_metrics.json"
    score_path = output_dir / "01_score_file.csv"

    metrics: dict = {}
    if metrics_path.exists():
        with open(metrics_path) as f:
            metrics = json.load(f)

    auc = float(metrics.get("auc_roc", 0.0))
    prec = float(metrics.get("precision_top20", 0.0))
    lift = float(metrics.get("lift_decile1", 0.0))
    gate_pass = auc >= vconfig.auc_threshold
    gate_label = "APROVADO" if gate_pass else "BLOQUEADO"

    # Tier distribution
    tier_dist_table = ""
    hot_count = warm_count = total_leads = 0
    if score_path.exists():
        scores_df = pd.read_csv(score_path)
        total_leads = len(scores_df)
        tier_counts = scores_df["priority_tier"].value_counts()
        rows = []
        for tier in _TIER_ORDER:
            cnt = int(tier_counts.get(tier, 0))
            pct = cnt / total_leads * 100 if total_leads > 0 else 0.0
            rows.append(f"| {tier.capitalize()} | {cnt} | {pct:.1f}% | {_SLA_LABELS.get(tier, '')} |")
        tier_dist_table = "\n".join(rows)
        hot_count = int(tier_counts.get("hot", 0))
        warm_count = int(tier_counts.get("warm", 0))

    # Base converted count for exception flag
    base_converted = 0
    leads_path = case_root / "data" / "raw" / "leads.csv"
    if leads_path.exists():
        try:
            leads_df = pd.read_csv(leads_path)
            if "converted" in leads_df.columns:
                base_converted = int(leads_df["converted"].astype(int).sum())
        except Exception:
            pass

    # ── Tier distribution chart ───────────────────────────────────────────────
    output_dir.mkdir(parents=True, exist_ok=True)
    tier_chart_png: Path | None = None
    if score_path.exists():
        tier_chart_png = _render_tier_chart(tier_counts, total_leads, output_dir)

    tier_chart_embed = (
        f"\n![Distribuicao de Tiers]({tier_chart_png.resolve()})\n"
        if tier_chart_png else ""
    )

    impact_brl = hot_count * vconfig.avg_deal_value_brl * vconfig.conversion_delta
    impact_label = f"R$ {impact_brl:,.0f}"
    conversion_delta_pct = f"{vconfig.conversion_delta * 100:.0f}"

    exc91 = _EXCEPTION_91 if 0 < base_converted < 100 else ""

    template_path = vconfig.report_template_path
    template = template_path.read_text(encoding="utf-8") if template_path.exists() else _FALLBACK_TEMPLATE

    substitutions = {
        "{{CLIENT_LABEL}}":          config.client_label,
        "{{ENGAGEMENT_DATE}}":       config.engagement_date,
        "{{ANALYST}}":               config.analyst,
        "{{TOTAL_LEADS}}":           str(total_leads),
        "{{GATE_PASS}}":             gate_label,
        "{{AUC_ROC}}":               str(round(auc, 4)),
        "{{AUC_ROC_PCT}}":           f"{auc * 100:.1f}",
        "{{PRECISION_TOP20}}":       str(round(prec, 4)),
        "{{LIFT_D1}}":               str(round(lift, 4)),
        "{{TIER_DISTRIBUTION_TABLE}}": (
            tier_chart_embed
            + "| Tier | Leads | % da Base | SLA Sugerido |\n"
            "|------|-------|-----------|---------------|\n"
            + tier_dist_table
        ),
        "{{IMPACT_SECTION}}": _build_impact_section(
            gate_pass=gate_pass,
            auc=auc,
            threshold=vconfig.auc_threshold,
            hot_count=hot_count,
            warm_count=warm_count,
            conversion_delta_pct=conversion_delta_pct,
            impact_label=impact_label,
            avg_deal_value=vconfig.avg_deal_value_brl,
            is_saas=(config.icp == "saas"),
        ),
        "{{HOT_COUNT}}":             str(hot_count),
        "{{WARM_COUNT}}":            str(warm_count),
        "{{CONVERSION_DELTA_PCT}}":  conversion_delta_pct,
        "{{MRR_IMPACT_ESTIMATE}}":   impact_label,
        "{{REVENUE_ESTIMATE}}":      impact_label,
        "{{AVG_DEAL_VALUE}}":        f"{vconfig.avg_deal_value_brl:,.0f}",
        "{{EXCEPTION_91}}":          exc91,
        "{{EXCEPTION_92}}":          "",
    }

    rendered = template
    for k, v in substitutions.items():
        rendered = rendered.replace(k, v)

    md_path = output_dir / "04_executive_report.md"
    md_path.write_text(rendered, encoding="utf-8")

    pdf_path = output_dir / "04_executive_report.pdf"
    ok = compile_pdf(md_path, pdf_path)
    if not ok:
        pdf_path = None
    else:
        pages = count_pages(pdf_path)
        if pages is not None and pages > 10:
            print(f"  [WARN] 04_executive_report.pdf has {pages} pages (limit: 10)")

    gate_str = "PASS" if gate_pass else "FAIL"
    print(f"  [AQUIS-001] Entregavel 4: {md_path}" + (" + PDF" if pdf_path else " (no PDF)") + f" | Gate: {gate_str}")
    return md_path, pdf_path, gate_pass
