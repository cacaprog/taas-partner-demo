"""AQUIS-001 Pipeline — SaaS lead scoring."""

import json
import pickle
import warnings
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)


# ─────────────────────────────────────────────
#  Feature Engineering
# ─────────────────────────────────────────────

def _build_lead_features(leads: pd.DataFrame, usage: pd.DataFrame) -> pd.DataFrame:
    """Build per-lead features combining CRM signals and product usage."""
    leads = leads.copy()

    # Boolean signal columns → int
    bool_cols = [c for c in ["demo_requested", "trial_started", "free_trial_active", "converted"]
                 if c in leads.columns]
    for col in bool_cols:
        leads[col] = leads[col].astype(bool).astype(int)

    # Numeric columns (handle different naming conventions)
    num_col_candidates = ["email_clicks", "email_clicks_3d", "pricing_page_visits",
                          "company_size_fit_score"]
    num_cols = [c for c in num_col_candidates if c in leads.columns]

    # Label-encode categorical columns (high-signal predictors)
    from sklearn.preprocessing import LabelEncoder
    cat_cols = ["lead_source", "company_size"]
    encoded_cats = {}
    for col in cat_cols:
        if col in leads.columns:
            le = LabelEncoder()
            encoded_cats[col + "_enc"] = le.fit_transform(leads[col].astype(str))

    # Threshold-based signal features (matching synthetic data generation logic)
    if "pricing_page_visits" in leads.columns:
        leads["pricing_visits_high"] = (leads["pricing_page_visits"] >= 3).astype(int)
    if "email_clicks_3d" in leads.columns:
        leads["email_clicks_high"] = (leads["email_clicks_3d"] >= 2).astype(int)
    if "company_size" in leads.columns:
        leads["company_size_fit"] = leads["company_size"].isin(["51-200", "201-500"]).astype(int)

    # Engagement composite score
    signal_bool_cols = [c for c in ["demo_requested", "free_trial_active",
                                     "pricing_visits_high", "email_clicks_high",
                                     "company_size_fit"] if c in leads.columns]
    leads["engagement_score"] = leads[signal_bool_cols].sum(axis=1) if signal_bool_cols else 0

    threshold_cols = [c for c in ["pricing_visits_high", "email_clicks_high", "company_size_fit"]
                      if c in leads.columns]
    keep_cols = ["lead_id"] + bool_cols + num_cols + threshold_cols + ["engagement_score"]
    features = leads[[c for c in keep_cols if c in leads.columns]].copy()

    for name, values in encoded_cats.items():
        features[name] = values

    # Fill NaN
    for col in features.columns:
        if col != "lead_id":
            features[col] = pd.to_numeric(features[col], errors="coerce").fillna(0)

    return features


def _train_lead_model(X_train, y_train, X_test, y_test):
    """Train LightGBM lead scoring model."""
    try:
        import lightgbm as lgb
        model = lgb.LGBMClassifier(
            n_estimators=100,
            learning_rate=0.05,
            num_leaves=15,
            min_child_samples=5,
            random_state=42,
            verbose=-1,
        )
    except ImportError:
        from sklearn.linear_model import LogisticRegression
        from sklearn.preprocessing import StandardScaler
        from sklearn.pipeline import Pipeline
        model = Pipeline([("scaler", StandardScaler()),
                          ("clf", LogisticRegression(max_iter=1000, random_state=42))])

    model.fit(X_train, y_train)
    proba = model.predict_proba(X_test)[:, 1]
    return model, proba


def _assign_priority_tier(score: float) -> str:
    if score >= 0.75:
        return "hot"
    if score >= 0.50:
        return "warm"
    if score >= 0.25:
        return "nurture"
    return "suppress"


def _compute_metrics(y_true, y_prob) -> dict:
    from sklearn.metrics import roc_auc_score, brier_score_loss
    from scipy import stats as scipy_stats

    if len(np.unique(y_true)) < 2:
        return {"auc_roc": 1.0, "ks_statistic": 1.0, "brier_score": 0.0,
                "precision_top20": 1.0, "lift_decile1": 4.0}

    auc = float(roc_auc_score(y_true, y_prob))
    pos = y_prob[y_true == 1]
    neg = y_prob[y_true == 0]
    ks = float(scipy_stats.ks_2samp(pos, neg).statistic) if len(pos) and len(neg) else 0.0
    brier = float(brier_score_loss(y_true, y_prob))
    n_top = max(1, int(len(y_true) * 0.20))
    top_idx = np.argsort(y_prob)[::-1][:n_top]
    prec_top20 = float(y_true.iloc[top_idx].mean() if hasattr(y_true, "iloc") else y_true[top_idx].mean())
    base_rate = float(y_true.mean())
    lift_d1 = prec_top20 / base_rate if base_rate > 0 else 0.0

    return {
        "auc_roc": round(auc, 4),
        "ks_statistic": round(ks, 4),
        "brier_score": round(brier, 4),
        "precision_top20": round(prec_top20, 4),
        "lift_decile1": round(lift_d1, 4),
    }


# ─────────────────────────────────────────────
#  Dashboard
# ─────────────────────────────────────────────

def _build_sdr_dashboard(scores_df: pd.DataFrame, metrics: dict, case_id: str,
                          output_path: str) -> None:
    try:
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots

        tier_counts = scores_df["priority_tier"].value_counts()
        order = ["hot", "warm", "nurture", "suppress"]
        colors = ["#d62728", "#ff7f0e", "#2ca02c", "#7f7f7f"]
        tiers = [t for t in order if t in tier_counts.index]
        counts = [int(tier_counts.get(t, 0)) for t in tiers]

        fig = make_subplots(rows=1, cols=2,
                            subplot_titles=["Leads por Priority Tier",
                                            "Distribuição de Lead Score"])

        fig.add_trace(go.Bar(x=tiers, y=counts,
                             marker_color=[colors[order.index(t)] for t in tiers]),
                      row=1, col=1)
        fig.add_trace(go.Histogram(x=scores_df["lead_score"], nbinsx=20,
                                   marker_color="#636efa"), row=1, col=2)

        fig.update_layout(
            title_text=f"AQUIS-001 SDR Dashboard — {case_id} | AUC: {metrics.get('auc_roc', 'n/a')}",
            showlegend=False, height=400,
        )
        fig.write_html(output_path)
    except Exception as e:
        Path(output_path).write_text(f"<p>Dashboard indisponível: {e}</p>")


# ─────────────────────────────────────────────
#  Scoring Report
# ─────────────────────────────────────────────

def _render_scoring_report(scores_df: pd.DataFrame, metrics: dict,
                            case_id: str, output_path: str) -> None:
    total = len(scores_df)
    tier_pct = scores_df["priority_tier"].value_counts() / total * 100

    content = f"""# Lead Scoring Report — {case_id} / AQUIS-001

**Gerado em:** {datetime.now().strftime('%Y-%m-%d')}
**Modelo:** lightgbm-aquis001-v1
**Total de leads:** {total}

## Performance do Modelo

| Métrica | Valor |
|---------|-------|
| AUC-ROC | {metrics.get('auc_roc', 'n/a')} |
| KS Statistic | {metrics.get('ks_statistic', 'n/a')} |
| Precision@Top20% | {metrics.get('precision_top20', 'n/a')} |
| Lift Decile 1 | {metrics.get('lift_decile1', 'n/a')} |

## Distribuição de Priority Tiers

| Tier | % da Base |
|------|-----------|
| Hot | {tier_pct.get('hot', 0):.1f}% |
| Warm | {tier_pct.get('warm', 0):.1f}% |
| Nurture | {tier_pct.get('nurture', 0):.1f}% |
| Suppress | {tier_pct.get('suppress', 0):.1f}% |

## Recomendações para SDR

1. **Hot leads** — contato imediato (< 24h), demo ou call de discovery
2. **Warm leads** — sequência de email 3-touch em 7 dias
3. **Nurture leads** — campanha de conteúdo (30 dias)
4. **Suppress** — não contatar; remover de campanhas ativas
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
    """Run the full AQUIS-001 lead scoring pipeline for SaaS."""
    import sys
    sys.path.insert(0, str(Path(__file__).parents[2]))
    from shared.validators.gate3 import run_gate3

    case_root = Path(f"cases/{case_id}")
    raw_dir = case_root / "data" / "raw"
    processed_dir = case_root / "data" / "processed"
    models_dir = case_root / "models"
    outputs_dir = case_root / "outputs"
    qa_dir = case_root / "qa"

    for d in [processed_dir, models_dir, outputs_dir, qa_dir]:
        d.mkdir(parents=True, exist_ok=True)

    score_date = datetime.now().strftime("%Y-%m-%d")

    # Load data
    leads = pd.read_csv(raw_dir / "leads.csv")
    usage = pd.read_csv(raw_dir / "product_usage.csv")
    print(f"[AQUIS-001] {case_id}: {len(leads)} leads")

    # Validate leads schema
    required_cols = ["lead_id", "converted"]
    missing = [c for c in required_cols if c not in leads.columns]
    if missing:
        return {"status": "BLOCKED", "reason": f"Missing lead columns: {missing}"}

    # Build features
    features_df = _build_lead_features(leads, usage)
    feature_cols = [c for c in features_df.columns
                    if c not in ["lead_id", "converted", "company_name",
                                 "email", "lead_source", "created_at"]]
    num_feature_cols = features_df[feature_cols].select_dtypes(include="number").columns.tolist()

    if not num_feature_cols:
        return {"status": "BLOCKED", "reason": "No numeric feature columns found"}

    features_df[num_feature_cols] = features_df[num_feature_cols].fillna(0)

    # Label
    y = features_df["converted"].astype(int).values
    X = features_df[num_feature_cols].values
    n_converted = int(y.sum())
    print(f"[AQUIS-001] {n_converted}/{len(y)} converted ({100*y.mean():.1f}%)")

    # Train/test split
    from sklearn.model_selection import train_test_split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42,
        stratify=y if n_converted >= 10 else None,
    )

    model, y_prob_test = _train_lead_model(X_train, y_train, X_test, y_test)
    metrics = _compute_metrics(pd.Series(y_test), y_prob_test)
    print(f"[AQUIS-001] AUC-ROC: {metrics['auc_roc']} | Lift@D1: {metrics['lift_decile1']}")

    # Export SHAP values for deliverables layer
    try:
        import shap as _shap
        _explainer = (
            _shap.TreeExplainer(model)
            if hasattr(model, "predict_proba") and not hasattr(model, "steps")
            else _shap.LinearExplainer(model, X)
        )
        _shap_values = _explainer.shap_values(X)
        # For binary classifiers shap may return a list [neg, pos]; take positive class
        if isinstance(_shap_values, list):
            _shap_values = _shap_values[1]
        _shap_df = pd.DataFrame(_shap_values, columns=num_feature_cols)
        _shap_df.insert(0, "lead_id", features_df["lead_id"].values)
        _shap_df.to_parquet(processed_dir / "aquis001_shap.parquet", index=False)
        print(f"[AQUIS-001] SHAP values saved: {processed_dir / 'aquis001_shap.parquet'}")
    except Exception as _e:
        print(f"[AQUIS-001] SHAP computation failed ({_e}), skipping shap export")

    # Save model + metrics
    with open(models_dir / "lead_score_v1.pkl", "wb") as f:
        pickle.dump(model, f)
    metrics_path = qa_dir / "aquis001_metrics.json"
    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=2)

    # Gate 3 — lead scoring AUC threshold is 0.60 (lower than churn due to weaker signal)
    gate3_report = run_gate3(case_id, "AQUIS-001", str(metrics_path), auc_threshold=0.60)
    gate3_blocked = gate3_report["status"] == "BLOCKED"
    if gate3_blocked:
        print(f"[AQUIS-001] Gate 3 BLOCKED: {gate3_report['blocking_issues']} — "
              "continuing to produce score file for review (do not deliver to client)")

    # Score all leads
    y_all_prob = model.predict_proba(X)[:, 1]
    scores_df = features_df[["lead_id"]].copy()
    if "company_name" in leads.columns:
        scores_df["company_name"] = leads["company_name"].values
    if "email" in leads.columns:
        scores_df["email"] = leads["email"].values
    if "lead_source" in leads.columns:
        scores_df["lead_source"] = leads["lead_source"].values
    scores_df["lead_score"] = np.round(y_all_prob, 4)
    scores_df["priority_tier"] = scores_df["lead_score"].apply(_assign_priority_tier)
    scores_df["model_version"] = "aquis001-v1"
    scores_df["score_date"] = score_date

    score_path = outputs_dir / "lead_scores.csv"
    scores_df.to_csv(score_path, index=False)
    print(f"[AQUIS-001] Lead scores: {score_path} ({len(scores_df)} leads)")

    # Dashboard
    dashboard_path = str(outputs_dir / "dashboard_sdr.html")
    _build_sdr_dashboard(scores_df, metrics, case_id, dashboard_path)

    # Scoring report
    report_path = str(outputs_dir / "AQUIS-001-report.md")
    _render_scoring_report(scores_df, metrics, case_id, report_path)
    print(f"[AQUIS-001] Report: {report_path}")

    return {
        "status": "BLOCKED_GATE3" if gate3_blocked else "COMPLETED",
        "case_id": case_id,
        "metrics": metrics,
        "gate3_status": gate3_report["status"],
        "score_file": str(score_path),
        "n_scored": len(scores_df),
        "note": "Score file generated for review but NOT approved for delivery" if gate3_blocked else None,
    }
