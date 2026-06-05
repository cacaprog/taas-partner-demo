"""EXPAN-001 Pipeline — Moda LTV projection and RFM segmentation."""

import json
import warnings
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=FutureWarning)


# ─────────────────────────────────────────────
#  RFM Segmentation (7 named segments)
# ─────────────────────────────────────────────

def _compute_rfm(orders: pd.DataFrame, ref_date: pd.Timestamp) -> pd.DataFrame:
    """Compute RFM scores and assign named segments."""
    completed = orders[orders["order_status"] == "completed"].copy()
    grp = completed.groupby("customer_id")

    recency = (ref_date - grp["order_date"].max()).dt.days.rename("recency_days")
    frequency = grp["order_id"].count().rename("frequency")
    monetary = grp["gmv"].sum().rename("monetary_total")

    rfm = pd.concat([recency, frequency, monetary], axis=1).reset_index()

    # Quintile scoring (1–5 per dimension, 5 = best)
    rfm["r_score"] = pd.qcut(rfm["recency_days"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["m_score"] = pd.qcut(rfm["monetary_total"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["rfm_score"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]

    def _segment(row):
        r, f, m = row["r_score"], row["f_score"], row["m_score"]
        score = row["rfm_score"]
        if r >= 4 and f >= 4:
            return "champion"
        if r >= 3 and f >= 3:
            return "loyal"
        if r >= 3 and f <= 2:
            return "potential"
        if r >= 4 and f <= 1:
            return "new"
        if r <= 2 and f >= 3:
            return "at_risk"
        if r <= 2 and f <= 2 and score >= 6:
            return "hibernating"
        return "lost"

    rfm["rfm_segment"] = rfm.apply(_segment, axis=1)
    return rfm


# ─────────────────────────────────────────────
#  LTV Projection
# ─────────────────────────────────────────────

def _project_ltv(orders: pd.DataFrame, rfm: pd.DataFrame,
                  ref_date: pd.Timestamp) -> pd.DataFrame:
    """Project 12-month and 24-month LTV per customer using cohort-based rates."""
    completed = orders[orders["order_status"] == "completed"].copy()

    # Historical monthly purchase rate per customer (last 12 months)
    hist_start = ref_date - pd.Timedelta(days=365)
    recent = completed[completed["order_date"] >= hist_start]
    monthly_rate = recent.groupby("customer_id")["order_id"].count() / 12.0
    avg_order_val = recent.groupby("customer_id")["gmv"].mean()

    ltv = rfm[["customer_id", "rfm_segment", "monetary_total", "frequency"]].copy()
    ltv["monthly_orders"] = ltv["customer_id"].map(monthly_rate).fillna(0.0)
    ltv["avg_order_value"] = ltv["customer_id"].map(avg_order_val).fillna(
        completed["gmv"].mean() if len(completed) else 0.0
    )

    # Segment-based retention multipliers (calibrated from cohort data)
    segment_retention = {
        "champion": 0.90,
        "loyal": 0.80,
        "potential": 0.60,
        "new": 0.50,
        "at_risk": 0.30,
        "hibernating": 0.15,
        "lost": 0.05,
    }
    ltv["retention_rate"] = ltv["rfm_segment"].map(segment_retention).fillna(0.30)

    ltv["ltv_12m"] = (ltv["monthly_orders"] * ltv["avg_order_value"] * 12 * ltv["retention_rate"]).round(2)
    ltv["ltv_24m"] = (ltv["monthly_orders"] * ltv["avg_order_value"] * 24 * ltv["retention_rate"] ** 2).round(2)

    return ltv


# ─────────────────────────────────────────────
#  Segment Score File
# ─────────────────────────────────────────────

def _build_segment_score_file(orders: pd.DataFrame, rfm: pd.DataFrame,
                               ltv: pd.DataFrame, score_date: str,
                               model_version: str) -> pd.DataFrame:
    """Merge RFM + LTV into the segments score file."""
    email_map = (orders.drop_duplicates("customer_id")
                 .set_index("customer_id")["customer_email"]
                 if "customer_email" in orders.columns else pd.Series(dtype=str))

    scores = rfm[["customer_id", "recency_days", "frequency", "monetary_total",
                  "rfm_segment", "rfm_score"]].merge(
        ltv[["customer_id", "ltv_12m", "ltv_24m", "retention_rate"]], on="customer_id", how="left"
    )

    scores["customer_email"] = scores["customer_id"].map(email_map).fillna("")
    scores["churn_score"] = (1 - scores["retention_rate"]).round(3)
    scores["risk_segment"] = scores["churn_score"].apply(
        lambda s: "critical" if s >= 0.80 else ("high" if s >= 0.60 else ("medium" if s >= 0.40 else "low"))
    )
    scores["model_version"] = model_version
    scores["score_date"] = score_date
    scores["valid_until"] = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")

    return scores


# ─────────────────────────────────────────────
#  Dashboard
# ─────────────────────────────────────────────

def _build_segmentation_dashboard(rfm: pd.DataFrame, ltv: pd.DataFrame,
                                   case_id: str, output_path: str) -> None:
    try:
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots

        seg_counts = rfm["rfm_segment"].value_counts()
        seg_ltv = ltv.groupby("rfm_segment")["ltv_12m"].mean().round(2)
        segs = seg_counts.index.tolist()

        fig = make_subplots(rows=1, cols=2,
                            subplot_titles=["Clientes por Segmento RFM",
                                            "LTV 12m Médio por Segmento"])
        colors = ["#636efa", "#ef553b", "#00cc96", "#ab63fa", "#ffa15a", "#19d3f3", "#ff6692"]

        fig.add_trace(go.Bar(x=segs, y=seg_counts.values.tolist(),
                             marker_color=colors[:len(segs)]), row=1, col=1)
        ltv_vals = [float(seg_ltv.get(s, 0)) for s in segs]
        fig.add_trace(go.Bar(x=segs, y=ltv_vals,
                             marker_color=colors[:len(segs)]), row=1, col=2)

        fig.update_layout(title_text=f"EXPAN-001 Segmentation — {case_id}",
                          showlegend=False, height=400)
        fig.write_html(output_path)
    except Exception as e:
        Path(output_path).write_text(f"<p>Dashboard indisponível: {e}</p>")


# ─────────────────────────────────────────────
#  LTV Report
# ─────────────────────────────────────────────

def _render_ltv_report(rfm: pd.DataFrame, ltv: pd.DataFrame,
                        case_id: str, output_path: str) -> None:
    total = len(rfm)
    seg_counts = rfm["rfm_segment"].value_counts()
    seg_ltv = ltv.groupby("rfm_segment")["ltv_12m"].mean().round(2)
    total_ltv_12m = ltv["ltv_12m"].sum().round(2)
    total_ltv_24m = ltv["ltv_24m"].sum().round(2)

    champion_count = seg_counts.get("champion", 0)
    champion_pct = 100 * champion_count / total if total > 0 else 0

    content = f"""# LTV + RFM Report — {case_id} / EXPAN-001

**Gerado em:** {datetime.now().strftime('%Y-%m-%d')}
**Total de clientes:** {total}

## ## 1. LTV Projetado

| Horizonte | LTV Total da Base |
|-----------|-----------------|
| 12 meses | R$ {total_ltv_12m:,.2f} |
| 24 meses | R$ {total_ltv_24m:,.2f} |

## ## 2. Segmentação RFM

| Segmento | Clientes | % | LTV 12m Médio |
|----------|----------|---|--------------|
"""
    for seg, cnt in seg_counts.items():
        pct = 100 * cnt / total
        avg_ltv = seg_ltv.get(seg, 0)
        content += f"| {seg} | {cnt} | {pct:.1f}% | R$ {avg_ltv:,.2f} |\n"

    content += f"""
## ## 3. Perfil do Segmento High-Value

Segmento **champion**: {champion_count} clientes ({champion_pct:.1f}% da base).
LTV 12m médio: R$ {seg_ltv.get('champion', 0):,.2f}

## ## 4. Recomendações

1. **Champions** — Programa de embaixadores; upsell para categorias premium
2. **Loyal** — Cross-sell categorias complementares; early access a lançamentos
3. **At Risk** — Campanha win-back com desconto personalizado (ver RETEN-001)
4. **Lost** — Segmento para análise de motivo; baixo ROI em reativação direta

## ## 5. Ações de Expansão Recomendadas

- Alocar 30% do budget de mídia paga para retenção de Champions
- Programa de referral com incentivo para Loyal (LTV indica capacidade de influência)
- Email automation quarterly para hibernating/at_risk com catálogo atualizado
"""
    Path(output_path).write_text(content, encoding="utf-8")
    try:
        import subprocess
        pdf_path = output_path.replace(".md", ".pdf")
        subprocess.run(["pandoc", output_path, "-o", pdf_path], capture_output=True, timeout=30)
    except Exception:
        pass


# ─────────────────────────────────────────────
#  Main Entry Point
# ─────────────────────────────────────────────

def run(case_id: str) -> dict:
    """Run the full EXPAN-001 LTV + segmentation pipeline for Moda."""
    import sys
    sys.path.insert(0, str(Path(__file__).parents[2]))
    from shared.validators.gate4 import run_gate4

    case_root = Path(f"cases/{case_id}")
    interim_dir = case_root / "data" / "interim"
    processed_dir = case_root / "data" / "processed"
    outputs_dir = case_root / "outputs"
    qa_dir = case_root / "qa"

    for d in [processed_dir, outputs_dir, qa_dir]:
        d.mkdir(parents=True, exist_ok=True)

    score_date = datetime.now().strftime("%Y-%m-%d")
    model_version = "expan-001-v1"

    # Load data
    orders = pd.read_parquet(interim_dir / "orders_std.parquet")
    orders["order_date"] = pd.to_datetime(orders["order_date"])
    ref_date = orders["order_date"].max()
    print(f"[EXPAN-001] {case_id}: {len(orders)} orders, ref_date={ref_date.date()}")

    # RFM segmentation
    rfm = _compute_rfm(orders, ref_date)
    print(f"[EXPAN-001] RFM segments: {rfm['rfm_segment'].value_counts().to_dict()}")

    # LTV projection
    ltv = _project_ltv(orders, rfm, ref_date)

    # Score file
    score_df = _build_segment_score_file(orders, rfm, ltv, score_date, model_version)
    score_path = outputs_dir / "segments_score_file.csv"
    score_df.to_csv(score_path, index=False)
    print(f"[EXPAN-001] Score file: {score_path} ({len(score_df)} rows)")

    # Dashboard
    dashboard_path = str(outputs_dir / "dashboard_segments.html")
    _build_segmentation_dashboard(rfm, ltv, case_id, dashboard_path)
    print(f"[EXPAN-001] Dashboard: {dashboard_path}")

    # LTV report
    report_path = str(outputs_dir / "EXPAN-001-report.md")
    _render_ltv_report(rfm, ltv, case_id, report_path)
    print(f"[EXPAN-001] Report: {report_path}")

    # Gate 4
    gate4_report = run_gate4(case_id, "EXPAN-001")
    print(f"[EXPAN-001] Gate 4: {gate4_report['status']}")

    # Artifact manifest
    _manifest_dir = outputs_dir / "expan001"
    _manifest_dir.mkdir(parents=True, exist_ok=True)
    _manifest_artifacts = []
    for _role, _fname in [
        ("segments_score", "segments_score_file.csv"),
        ("segmentation_dashboard", "dashboard_segments.html"),
    ]:
        _fpath = outputs_dir / _fname
        if _fpath.exists():
            _manifest_artifacts.append({
                "role": _role,
                "path": f"outputs/{_fname}",
                "size_bytes": _fpath.stat().st_size,
            })
    with open(_manifest_dir / "manifest.json", "w") as _mf:
        json.dump({
            "case_id": case_id,
            "task_id": "EXPAN-001",
            "schema_version": "1.0",
            "generated_at": datetime.now().isoformat(),
            "gate_status": {"gate3": "N/A", "gate4": gate4_report["status"]},
            "artifacts": _manifest_artifacts,
        }, _mf, indent=2)

    return {
        "status": "COMPLETED",
        "case_id": case_id,
        "n_segments": rfm["rfm_segment"].nunique(),
        "n_customers": len(rfm),
        "total_ltv_12m": round(float(ltv["ltv_12m"].sum()), 2),
        "gate4_status": gate4_report["status"],
        "score_file": str(score_path),
    }
