from __future__ import annotations
import re
from datetime import date, timedelta
from pathlib import Path
import pandas as pd
from ..models import ModelCardSummary
from ..readers.qa_readers import read_gate3_report

_ALGO_MAP = {
    "lgbm": "Gradient Boosting (LightGBM)",
    "lightgbm": "Gradient Boosting (LightGBM)",
    "randomforest": "Random Forest",
    "logistic": "Regressão Logística",
    "xgboost": "Gradient Boosting (XGBoost)",
}

_SCORE_FILES = {
    "RETEN-001": "churn_scores.csv",
    "AQUIS-001": "lead_scores.csv",
    "EXPAN-001": "segments_score_file.csv",
}


def build(case_id: str, task_id: str) -> ModelCardSummary | None:
    outputs_dir = Path(__file__).parents[3] / "cases" / case_id / "outputs"
    qa_dir = Path(__file__).parents[3] / "cases" / case_id / "qa"

    model_card_path = qa_dir / "model_card.md"
    algorithm = "Gradient Boosting"
    key_features: list[str] = []

    if model_card_path.exists():
        text = model_card_path.read_text(encoding="utf-8")
        algo_match = re.search(r"(?:algoritmo|algorithm)[:\s]+([^\n]+)", text, re.IGNORECASE)
        if algo_match:
            raw = algo_match.group(1).strip().lower().replace(" ", "")
            algorithm = next((v for k, v in _ALGO_MAP.items() if k in raw), algo_match.group(1).strip())
        features_section = re.search(r"(?:top features?|principais variáveis)[:\s]*\n((?:[-*]\s+.+\n?)+)", text, re.IGNORECASE)
        if features_section:
            key_features = [
                re.sub(r"^[-*]\s+", "", line).strip()
                for line in features_section.group(1).splitlines()
                if line.strip()
            ][:3]

    gate3 = read_gate3_report(case_id) or {}
    auc_roc = 0.0
    checks = gate3.get("checks", [])
    for c in checks:
        if c.get("name") == "auc_roc":
            auc_roc = float(c.get("value", 0.0))
            break

    if auc_roc >= 0.80:
        performance_tier = f"Muito forte (AUC {auc_roc:.2f})"
    elif auc_roc >= 0.70:
        performance_tier = f"Forte (AUC {auc_roc:.2f})"
    elif auc_roc > 0:
        performance_tier = f"Aceitável (AUC {auc_roc:.2f})"
    else:
        performance_tier = "Não disponível"

    score_date = "—"
    valid_until = "—"
    model_version = "v1"
    score_file = _SCORE_FILES.get(task_id)
    if score_file:
        csv_path = outputs_dir / score_file
        if csv_path.exists():
            try:
                df = pd.read_csv(csv_path, nrows=1)
                if "score_date" in df.columns:
                    score_date = str(df["score_date"].iloc[0])
                    try:
                        d = date.fromisoformat(score_date)
                        valid_until = (d + timedelta(days=30)).isoformat()
                    except ValueError:
                        pass
                if "valid_until" in df.columns:
                    valid_until = str(df["valid_until"].iloc[0])
                if "model_version" in df.columns:
                    model_version = str(df["model_version"].iloc[0])
            except Exception:
                pass

    return ModelCardSummary(
        algorithm=algorithm,
        key_features=key_features or ["Recência de compra", "Frequência", "Valor monetário"],
        auc_roc=auc_roc,
        performance_tier=performance_tier,
        score_date=score_date,
        valid_until=valid_until,
        model_version=model_version,
    )
