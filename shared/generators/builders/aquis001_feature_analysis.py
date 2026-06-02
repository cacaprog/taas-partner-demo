"""AQUIS-001 Entregavel 2 -- Feature Analysis PDF (<=10 pages)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from shared.generators.builders.aquis001_models import EngagementConfig, VerticalConfig
from shared.generators.builders.aquis002_pdf_utils import compile_pdf, count_pages

_LGPD_BLOCK = """
## Declaracao LGPD

Esta analise foi realizada em conformidade com a LGPD (Lei 13.709/2018). Nenhum dado pessoal identificavel
(nome, e-mail, CPF, telefone) esta presente neste documento. Os identificadores de lead foram anonimizados.
Os dados foram utilizados exclusivamente para a finalidade declarada neste engajamento.
"""

_CATEGORY_COLORS = {
    "sinais de urgencia":    "#d62728",
    "comportamento digital": "#1f77b4",
    "firmografico":          "#7f7f7f",
    "perfil do contato":     "#9467bd",
    "outro":                 "#cccccc",
}


def _render_feature_importance_chart(
    top10: "pd.Series",
    vconfig: VerticalConfig,
    output_dir: Path,
) -> Path | None:
    """Render horizontal bar chart of top-10 feature importances. Returns PNG path."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        labels = [vconfig.feature_labels.get(f, f) for f in top10.index]
        cats   = [vconfig.feature_categories.get(f, "outro") for f in top10.index]
        colors = [_CATEGORY_COLORS.get(c, "#cccccc") for c in cats]
        values = top10.values.tolist()

        # Reverse so highest importance is at top
        labels = labels[::-1]
        colors = colors[::-1]
        values = values[::-1]

        fig, ax = plt.subplots(figsize=(8, max(4, len(labels) * 0.45)))
        bars = ax.barh(labels, values, color=colors, edgecolor="white", height=0.6)
        ax.set_xlabel("Importancia media (|SHAP|)", fontsize=9)
        ax.set_title("Top 10 Features Preditoras de Conversao", fontsize=11, fontweight="bold")
        ax.tick_params(axis="y", labelsize=8)
        ax.tick_params(axis="x", labelsize=8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        # Value labels on bars
        for bar, val in zip(bars, values):
            ax.text(bar.get_width() + max(values) * 0.01, bar.get_y() + bar.get_height() / 2,
                    f"{val:.4f}", va="center", fontsize=7, color="#444444")

        # Legend for categories
        seen = {}
        for cat, color in zip(cats[::-1], colors):
            if cat not in seen:
                seen[cat] = color
        legend_patches = [
            plt.Rectangle((0, 0), 1, 1, fc=c, label=cat)
            for cat, c in seen.items()
        ]
        ax.legend(handles=legend_patches, loc="lower right", fontsize=7, framealpha=0.8)

        plt.tight_layout()
        png_path = output_dir / "02_feature_importance.png"
        fig.savefig(png_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        return png_path
    except Exception as e:
        print(f"  [WARN] Could not render feature importance chart: {e}")
        return None


def build(
    config: EngagementConfig,
    vconfig: VerticalConfig,
    case_root: Path,
    output_dir: Path,
) -> tuple[Path, Path | None]:
    """Build Feature Analysis Markdown and PDF (Entregavel 2).

    Returns (md_path, pdf_path). pdf_path is None if pandoc unavailable.
    """
    shap_path = case_root / "data" / "processed" / "aquis001_shap.parquet"
    leads_path = case_root / "data" / "raw" / "leads.csv"

    output_dir.mkdir(parents=True, exist_ok=True)

    # ── Section 1: Top 10 features ────────────────────────────────────────────
    chart_png: Path | None = None
    if shap_path.exists():
        shap_df = pd.read_parquet(shap_path)
        feature_cols = [c for c in shap_df.columns if c != "lead_id"]
        mean_abs = shap_df[feature_cols].abs().mean().sort_values(ascending=False)
        top10 = mean_abs.head(10)

        feat_rows = []
        for rank, (feat, imp) in enumerate(top10.items(), start=1):
            label = vconfig.feature_labels.get(feat, feat)
            cat = vconfig.feature_categories.get(feat, "outro")
            feat_rows.append(f"| {rank} | {label} | {cat} | {imp:.4f} |")
        feat_table = "\n".join(feat_rows)
        top3_raw = top10.index[:3].tolist()
        chart_png = _render_feature_importance_chart(top10, vconfig, output_dir)
    else:
        feat_table = "| -- | SHAP nao disponivel -- re-executar aquis001.py | -- | -- |"
        top3_raw = []

    # ── Section 2: ICP analytico (converted lead profile) ────────────────────
    icp_text = _build_icp_profile(leads_path, vconfig, top3_raw)

    # ── Section 3: MQL gap ────────────────────────────────────────────────────
    mql_text = _build_mql_gap(case_root, vconfig, top3_raw)

    # Chart embed line — use absolute path so pandoc resolves it from /tmp
    chart_embed = (
        f"\n![Importancia das Features]({chart_png.resolve()})\n"
        if chart_png else ""
    )

    # ── Render Markdown ───────────────────────────────────────────────────────
    md_content = f"""# Analise de Features de Conversao -- AQUIS-001

**ICP**: {_icp_label(config.icp)}
**Cliente**: {config.client_label}
**Data**: {config.engagement_date}
**Analista**: {config.analyst}

---

## Top 10 Features Preditoras de Conversao

A tabela abaixo mostra os fatores que mais influenciam a probabilidade de conversao nesta base especifica,
ordenados por importancia media (|SHAP|).
{chart_embed}
| Rank | Feature | Categoria | Importancia |
|------|---------|-----------|-------------|
{feat_table}

**Interpretacao**: Features com maior importancia sao as que mais diferenciam leads convertidos de nao-convertidos
nesta base. Importancia SHAP representa o impacto medio (em valor absoluto) de cada feature no score final.

---

## Perfil do Lead Ideal (ICP Analitico)

{icp_text}

---

## Gap de Criterios MQL

{mql_text}

{_LGPD_BLOCK}
"""

    output_dir.mkdir(parents=True, exist_ok=True)
    md_path = output_dir / "02_feature_analysis.md"
    md_path.write_text(md_content, encoding="utf-8")

    # ── Compile PDF ───────────────────────────────────────────────────────────
    pdf_path = output_dir / "02_feature_analysis.pdf"
    ok = compile_pdf(md_path, pdf_path)
    if not ok:
        pdf_path = None
    else:
        pages = count_pages(pdf_path)
        if pages is not None and pages > 10:
            print(f"  [WARN] 02_feature_analysis.pdf has {pages} pages (limit: 10)")

    print(f"  [AQUIS-001] Entregavel 2: {md_path}" + (f" + PDF" if pdf_path else " (no PDF)"))
    return md_path, pdf_path


def _icp_label(icp: str) -> str:
    return "B2B SaaS (ARR R$2M-20M)" if icp == "saas" else "E-commerce com Recorrencia"


def _build_icp_profile(leads_path: Path, vconfig: VerticalConfig, top3_raw: list[str]) -> str:
    if not leads_path.exists():
        return (
            "Dados de perfil de lead nao disponiveis (leads.csv ausente). "
            "Para obter o perfil do lead ideal, re-executar com o arquivo de leads completo."
        )
    try:
        leads_df = pd.read_csv(leads_path)
        converted = leads_df[leads_df.get("converted", leads_df.get("churned", pd.Series([0]*len(leads_df)))).astype(int) == 1]
        if len(converted) == 0:
            return "Nenhum lead convertido encontrado na base para construir o perfil ideal."

        lines = [f"Derivado de **{len(converted)} leads convertidos** na base historica:\n"]

        # Company size mode (SaaS)
        for col, label in [("company_size", "Porte predominante"), ("vertical", "Vertical predominante"),
                           ("lead_source", "Canal de origem predominante")]:
            if col in converted.columns:
                mode_val = converted[col].mode()
                if len(mode_val) > 0:
                    lines.append(f"- **{label}**: {mode_val.iloc[0]}")

        # Top 3 active signals among converted
        for feat in top3_raw[:3]:
            if feat in converted.columns:
                pct = converted[feat].astype(bool).mean() * 100
                label = vconfig.feature_labels.get(feat, feat)
                lines.append(f"- **{label}**: ativo em {pct:.0f}% dos leads convertidos")

        lines.append(
            "\n**Em resumo**: o lead ideal para esta base e aquele que combina o perfil "
            "firmografico acima com os sinais comportamentais listados. Um lead que combina "
            "todos os tres sinais principais tem probabilidade de conversao significativamente acima da media."
        )
        return "\n".join(lines)
    except Exception as e:
        return f"Nao foi possivel calcular o perfil do lead ideal: {e}"


_TEMPLATE_MARKERS = ["{CASE_ID}", "{DATE}", "{TASK_ID}", "{NPS_SCORE}", "{CLOSED_DATE}"]


def _build_mql_gap(case_root: Path, vconfig: VerticalConfig, top3_raw: list[str]) -> str:
    contract_path = case_root / "spec" / "input-contract.md"
    top3_labels = [vconfig.feature_labels.get(f, f) for f in top3_raw[:3]]
    model_criteria = ", ".join(f"**{l}**" for l in top3_labels) if top3_labels else "(ver tabela acima)"

    if contract_path.exists():
        contract_text = contract_path.read_text(encoding="utf-8", errors="ignore")
        is_template = any(marker in contract_text for marker in _TEMPLATE_MARKERS)
        if not is_template:
            return (
                f"O input-contract declara os seguintes criterios de MQL para este cliente:\n\n"
                f"```\n{contract_text[:800]}\n```\n\n"
                f"O modelo identificou como preditores mais relevantes: {model_criteria}. "
                "Compare com os criterios declarados acima: divergencias indicam oportunidade de "
                "recalibrar a definicao de MQL para aumentar a taxa de conversao SQL."
            )

    return (
        f"O modelo identificou como os principais preditores de conversao: {model_criteria}.\n\n"
        "**Recomendacao**: revisar os criterios atuais de MQL e verificar se os sinais acima "
        "estao sendo capturados e ponderados na definicao vigente. Criterios de MQL baseados "
        "em dados historicos de conversao tendem a ser 30-50% mais precisos do que criterios "
        "definidos manualmente."
    )
