"""AQUIS-001 Entregavel 1 -- Enriched score CSV with SHAP-derived factors."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from shared.generators.builders.aquis001_models import EngagementConfig, MissingInputDataError, VerticalConfig

_SLA_MAP = {
    "hot":      "Contato em ate 2 horas",
    "warm":     "Contato em ate 24 horas",
    "nurture":  "Fluxo automatizado",
    "suppress": "Nenhuma acao ativa",
}

_TIER_FALLBACK_FACTOR = {
    "hot":      "Score alto -- multiplos sinais de intencao detectados",
    "warm":     "Score medio -- alguns sinais de intencao presentes",
    "nurture":  "Score baixo -- poucos sinais detectados",
    "suppress": "Score muito baixo -- fora do perfil de ICP",
}


def build(
    config: EngagementConfig,
    vconfig: VerticalConfig,
    case_root: Path,
    output_dir: Path,
) -> Path:
    """Build enriched score CSV (Entregavel 1).

    Returns path to output_dir/01_score_file.csv.
    """
    scores_path = case_root / "outputs" / "lead_scores.csv"
    if not scores_path.exists():
        raise MissingInputDataError(f"lead_scores.csv not found: {scores_path}")

    scores_df = pd.read_csv(scores_path)

    # ── SHAP-derived factors ──────────────────────────────────────────────────
    shap_path = case_root / "data" / "processed" / "aquis001_shap.parquet"
    if shap_path.exists():
        shap_df = pd.read_parquet(shap_path)
        merged = scores_df.merge(shap_df, on="lead_id", how="left")
        feature_cols = [c for c in shap_df.columns if c != "lead_id"]
        # Ensure feature columns are numeric before SHAP operations
        for fc in feature_cols:
            merged[fc] = pd.to_numeric(merged[fc], errors="coerce").fillna(0.0)
        top1, top2, top3, approaches = [], [], [], []
        for _, row in merged.iterrows():
            tier = str(row.get("priority_tier", "suppress"))
            shap_vals = row[feature_cols].astype(float).abs()
            top_feats = shap_vals.nlargest(3).index.tolist()
            labels = [vconfig.feature_labels.get(f, f) for f in top_feats]
            # Pad to 3 entries
            while len(labels) < 3:
                labels.append(labels[-1] if labels else "")
            top1.append(labels[0])
            top2.append(labels[1])
            top3.append(labels[2])
            raw_feat = top_feats[0] if top_feats else ""
            approach = vconfig.approach_overrides.get(
                (tier, raw_feat),
                vconfig.approach_defaults.get(tier, "Ver score para detalhes"),
            )
            approaches.append(approach)
        scores_df = merged.drop(columns=feature_cols, errors="ignore")
        scores_df["top_factor_1"] = top1
        scores_df["top_factor_2"] = top2
        scores_df["top_factor_3"] = top3
        scores_df["recommended_approach"] = approaches
    else:
        scores_df["top_factor_1"] = scores_df["priority_tier"].map(_TIER_FALLBACK_FACTOR)
        scores_df["top_factor_2"] = scores_df["top_factor_1"]
        scores_df["top_factor_3"] = scores_df["top_factor_1"]
        scores_df["recommended_approach"] = scores_df["priority_tier"].map(
            vconfig.approach_defaults
        )

    scores_df["suggested_sla"] = scores_df["priority_tier"].map(_SLA_MAP)

    # ── ICP-specific columns from raw leads ───────────────────────────────────
    leads_path = case_root / "data" / "raw" / "leads.csv"
    if leads_path.exists():
        leads_df = pd.read_csv(leads_path)
        id_col = "lead_id" if "lead_id" in leads_df.columns else leads_df.columns[0]
        for col in vconfig.icp_score_columns:
            if col in leads_df.columns and col not in scores_df.columns:
                col_map = leads_df.set_index(id_col)[col]
                scores_df[col] = scores_df["lead_id"].map(col_map)

    # ── Strip email (PII) ──────────────────────────────────────────────────────
    scores_df = scores_df.drop(columns=["email"], errors="ignore")

    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / "01_score_file.csv"
    scores_df.to_csv(out_path, index=False)
    print(f"  [AQUIS-001] Entregavel 1: {out_path} ({len(scores_df)} leads)")
    return out_path
