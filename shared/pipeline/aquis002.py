"""AQUIS-002 Pipeline — Pet cohort analysis by acquisition channel."""

import json
import warnings
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=FutureWarning)


# ─────────────────────────────────────────────
#  Cohort Analysis
# ─────────────────────────────────────────────

def _build_cohort_table(orders: pd.DataFrame, ref_date: pd.Timestamp) -> pd.DataFrame:
    """Build D30/D90/D180/D365 retention cohorts by acquisition channel."""
    completed = orders[orders["order_status"] == "completed"].copy()
    first_order = (
        completed.groupby("customer_id")
        .agg(first_order_date=("order_date", "min"),
             channel=("channel_source", "first"))
        .reset_index()
    )

    rows = []
    for _, cust in first_order.iterrows():
        cid = cust["customer_id"]
        ch = cust["channel"]
        fod = cust["first_order_date"]
        cust_orders = completed[completed["customer_id"] == cid]["order_date"]
        for window_days in [30, 90, 180, 365]:
            cutoff = fod + pd.Timedelta(days=window_days)
            if cutoff > ref_date:
                retained = None
            else:
                retained = int((cust_orders > fod) & (cust_orders <= cutoff)).any() if len(cust_orders) > 1 else 0
            rows.append({"customer_id": cid, "channel": ch, f"retained_d{window_days}": retained})

    cohort_df = pd.DataFrame(rows)
    # Pivot to one row per customer
    wide = first_order.merge(
        cohort_df.groupby("customer_id").first().reset_index(),
        on="customer_id", how="left"
    )
    return wide


def _cohort_retention_by_channel(orders: pd.DataFrame, ref_date: pd.Timestamp) -> pd.DataFrame:
    """Aggregate retention rates by channel at each window."""
    completed = orders[orders["order_status"] == "completed"].copy()
    first_order = (
        completed.groupby("customer_id")
        .agg(first_order_date=("order_date", "min"),
             channel=("channel_source", "first"))
        .reset_index()
    )

    rows = []
    for channel, grp in first_order.groupby("channel"):
        n_cohort = len(grp)
        row = {"channel": channel, "n_customers": n_cohort}
        for window_days, label in [(30, "d30"), (90, "d90"), (180, "d180"), (365, "d365")]:
            reachable = 0
            retained = 0
            for _, cust in grp.iterrows():
                fod = cust["first_order_date"]
                cutoff = fod + pd.Timedelta(days=window_days)
                if cutoff > ref_date:
                    continue
                reachable += 1
                cust_orders = completed[
                    (completed["customer_id"] == cust["customer_id"]) &
                    (completed["order_date"] > fod) &
                    (completed["order_date"] <= cutoff)
                ]
                if len(cust_orders) > 0:
                    retained += 1
            row[f"retention_{label}"] = round(retained / reachable, 3) if reachable > 0 else None
        rows.append(row)

    return pd.DataFrame(rows)


def _compute_ltv_by_channel(orders: pd.DataFrame) -> pd.DataFrame:
    """LTV by channel: average total GMV per customer per channel."""
    completed = orders[orders["order_status"] == "completed"].copy()
    first_ch = (
        completed.groupby("customer_id")["channel_source"]
        .first().reset_index().rename(columns={"channel_source": "channel"})
    )
    total_gmv = (
        completed.groupby("customer_id")["gmv"]
        .sum().reset_index().rename(columns={"gmv": "total_gmv"})
    )
    merged = total_gmv.merge(first_ch, on="customer_id")
    ltv = merged.groupby("channel").agg(
        avg_ltv=("total_gmv", "mean"),
        total_revenue=("total_gmv", "sum"),
        n_customers=("customer_id", "count"),
    ).reset_index()
    ltv["avg_ltv"] = ltv["avg_ltv"].round(2)
    ltv["total_revenue"] = ltv["total_revenue"].round(2)
    return ltv


def _rank_channels(retention_df: pd.DataFrame, ltv_df: pd.DataFrame) -> pd.DataFrame:
    """Rank channels by LTV × D90 retention quality score."""
    merged = ltv_df.merge(retention_df[["channel", "retention_d90"]], on="channel", how="left")
    merged["retention_d90"] = merged["retention_d90"].fillna(0.0)
    merged["quality_score"] = (merged["avg_ltv"] / max(merged["avg_ltv"].max(), 1)) * merged["retention_d90"]
    merged = merged.sort_values("quality_score", ascending=False).reset_index(drop=True)
    merged["rank"] = merged.index + 1
    return merged


# ─────────────────────────────────────────────
#  Dashboard
# ─────────────────────────────────────────────

def _build_cohort_dashboard(retention_df: pd.DataFrame, ltv_df: pd.DataFrame,
                             channel_ranking: pd.DataFrame, case_id: str,
                             output_path: str) -> None:
    try:
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots

        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=[
                "Retenção D90 por Canal", "LTV Médio por Canal",
                "Ranking de Canais (Quality Score)", "Receita Total por Canal",
            ],
        )

        channels = retention_df["channel"].tolist()
        colors = ["#636efa", "#ef553b", "#00cc96", "#ab63fa", "#ffa15a", "#19d3f3"]

        # Retention D90
        d90 = [float(r) if r is not None else 0 for r in retention_df["retention_d90"]]
        fig.add_trace(go.Bar(x=channels, y=d90, name="D90", marker_color=colors[:len(channels)]),
                      row=1, col=1)

        # Avg LTV
        ltv_ch = ltv_df["channel"].tolist()
        ltv_vals = ltv_df["avg_ltv"].tolist()
        fig.add_trace(go.Bar(x=ltv_ch, y=ltv_vals, name="Avg LTV", marker_color=colors[:len(ltv_ch)]),
                      row=1, col=2)

        # Quality score ranking
        rank_ch = channel_ranking["channel"].tolist()
        rank_scores = channel_ranking["quality_score"].tolist()
        fig.add_trace(go.Bar(x=rank_ch, y=rank_scores, name="Quality Score",
                             marker_color=colors[:len(rank_ch)]), row=2, col=1)

        # Total revenue
        fig.add_trace(go.Bar(x=ltv_ch, y=ltv_df["total_revenue"].tolist(), name="Revenue",
                             marker_color=colors[:len(ltv_ch)]), row=2, col=2)

        fig.update_layout(
            title_text=f"AQUIS-002 Cohort Dashboard — {case_id}",
            showlegend=False, height=600,
        )
        fig.write_html(output_path)
    except Exception as e:
        Path(output_path).write_text(f"<p>Dashboard indisponível: {e}</p>")


# ─────────────────────────────────────────────
#  Budget Memo
# ─────────────────────────────────────────────

def _render_budget_memo(channel_ranking: pd.DataFrame, ltv_df: pd.DataFrame,
                         case_id: str, output_path: str) -> None:
    top_channel = channel_ranking.iloc[0]["channel"] if len(channel_ranking) else "—"
    bottom_channel = channel_ranking.iloc[-1]["channel"] if len(channel_ranking) > 1 else "—"
    top_ltv = channel_ranking.iloc[0]["avg_ltv"] if len(channel_ranking) else 0

    content = f"""# Budget Reallocation Memo — {case_id} / AQUIS-002

**Gerado em:** {datetime.now().strftime('%Y-%m-%d')}

## Resumo Executivo

Análise de {len(channel_ranking)} canais de aquisição com base em cohort retention (D30–D365) e LTV.

## Ranking de Canais

| Rank | Canal | LTV Médio (R$) | Retenção D90 | Quality Score |
|------|-------|---------------|--------------|---------------|
"""
    for _, row in channel_ranking.iterrows():
        d90 = f"{100*row.get('retention_d90', 0):.1f}%" if row.get('retention_d90') is not None else "—"
        content += f"| {int(row['rank'])} | {row['channel']} | R$ {row['avg_ltv']:.2f} | {d90} | {row['quality_score']:.3f} |\n"

    content += f"""
## Recomendação

**Aumentar investimento**: {top_channel} (LTV médio R$ {top_ltv:.2f})

**Reduzir / revisar**: {bottom_channel}

## Próximos Passos

1. Definir aumento de orçamento para canais top-2 no próximo trimestre
2. A/B test de criativo em {top_channel} com controle de LTV aos 90 dias
3. Revisar targeting de {bottom_channel} ou descontinuar
"""
    Path(output_path).write_text(content, encoding="utf-8")
    # PDF graceful degradation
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
    """Run the full AQUIS-002 cohort analysis pipeline for Pet."""
    case_root = Path(f"cases/{case_id}")
    interim_dir = case_root / "data" / "interim"
    processed_dir = case_root / "data" / "processed"
    outputs_dir = case_root / "outputs"

    for d in [processed_dir, outputs_dir]:
        d.mkdir(parents=True, exist_ok=True)

    # Load data
    orders = pd.read_parquet(interim_dir / "orders_std.parquet")
    orders["order_date"] = pd.to_datetime(orders["order_date"])
    ref_date = orders["order_date"].max()

    print(f"[AQUIS-002] {case_id}: {len(orders)} orders, ref_date={ref_date.date()}")

    # Cohort retention by channel (simplified per-channel aggregate)
    retention_df = _cohort_retention_by_channel(orders, ref_date)
    cohort_path = processed_dir / "cohort_by_channel.parquet"
    retention_df.to_parquet(cohort_path, index=False)
    print(f"[AQUIS-002] Cohort table: {cohort_path}")

    # LTV by channel
    ltv_df = _compute_ltv_by_channel(orders)
    ltv_path = processed_dir / "ltv_channel.parquet"
    ltv_df.to_parquet(ltv_path, index=False)

    # Channel ranking
    channel_ranking = _rank_channels(retention_df, ltv_df)
    ranking_path = outputs_dir / "channel_ranking.csv"
    channel_ranking.to_csv(ranking_path, index=False)
    print(f"[AQUIS-002] Channel ranking: {ranking_path}")

    # Dashboard
    dashboard_path = str(outputs_dir / "cohort_dashboard.html")
    _build_cohort_dashboard(retention_df, ltv_df, channel_ranking, case_id, dashboard_path)
    print(f"[AQUIS-002] Dashboard: {dashboard_path}")

    # Budget memo
    memo_path = str(outputs_dir / "budget_reallocation_memo.md")
    _render_budget_memo(channel_ranking, ltv_df, case_id, memo_path)
    print(f"[AQUIS-002] Budget memo: {memo_path}")

    return {
        "status": "COMPLETED",
        "case_id": case_id,
        "n_channels": len(channel_ranking),
        "top_channel": channel_ranking.iloc[0]["channel"] if len(channel_ranking) else None,
        "channel_ranking": ranking_path.name,
    }
