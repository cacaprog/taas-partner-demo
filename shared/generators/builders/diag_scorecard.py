from __future__ import annotations
from ..models import ScorecardRow
from ..readers.qa_readers import read_gate1_report, read_scorecard_json


def _status(score: int) -> str:
    if score >= 85:
        return "ok"
    if score >= 65:
        return "warning"
    return "blocked"


def _nota(scores: list[int]) -> int:
    return round(sum(scores) / len(scores))


def build(case_id: str) -> list[ScorecardRow]:
    """Derive per-source, per-dimension scores from gate1 checks and quality_metrics.

    The pipeline doesn't produce dimensional scores directly — this builder maps
    the existing check results to the 4 dimensions for each known source file.
    """
    gate1 = read_gate1_report(case_id) or {}
    scorecard = read_scorecard_json(case_id) or {}

    qm = scorecard.get("quality_metrics", {})
    checks = {c["name"]: c for c in gate1.get("checks", [])}

    customer_id_fill   = float(qm.get("customer_id_fill_rate",   0.80))
    channel_fill       = float(qm.get("channel_source_fill_rate", 0.80))
    history_months     = float(qm.get("history_months",           18.0))
    gmv_positive_rate  = float(qm.get("gmv_positive_rate",        1.0))
    schema_ok          = checks.get("schema_compliance", {}).get("passed", True)
    neg_gmv_check      = checks.get("negative_gmv", {})
    n_negative         = int(neg_gmv_check.get("n_negative", 0))
    total_rows         = int(qm.get("total_rows", 1) or 1)
    dup_ok             = checks.get("duplicate_order_ids", {}).get("passed", True)

    # ── orders.csv ───────────────────────────────────────────────────────────
    ord_completude    = round(customer_id_fill * 100)
    # consistency: dock 12 pts for negative GMV (flagged check), 5 pts for dupes
    ord_consistencia  = 100 - (12 if not neg_gmv_check.get("passed", True) else 0) \
                            - (5  if not dup_ok else 0)
    # temporality: 36 months = full score; scale linearly, floor at 50
    ord_temporalidade = max(50, min(100, round(history_months / 36 * 100)))
    ord_granularidade = 100 if schema_ok else 60
    ord_nota          = _nota([ord_completude, ord_consistencia, ord_temporalidade, ord_granularidade])

    # ── esp_events.csv ───────────────────────────────────────────────────────
    esp_completude    = round(channel_fill * 100)
    esp_consistencia  = 88                   # no specific consistency check — schema only
    esp_temporalidade = max(50, min(100, round(history_months / 36 * 100)))
    esp_granularidade = 100 if schema_ok else 60
    esp_nota          = _nota([esp_completude, esp_consistencia, esp_temporalidade, esp_granularidade])

    # ── subscriptions.csv ────────────────────────────────────────────────────
    sub_completude    = 80                   # no specific fill-rate check available
    sub_consistencia  = 90                   # no specific consistency check
    sub_temporalidade = max(50, min(95, round(history_months / 36 * 95)))
    sub_granularidade = 100 if schema_ok else 60
    sub_nota          = _nota([sub_completude, sub_consistencia, sub_temporalidade, sub_granularidade])

    return [
        ScorecardRow(
            source="orders.csv",
            completude=ord_completude,
            consistencia=ord_consistencia,
            temporalidade=ord_temporalidade,
            granularidade=ord_granularidade,
            nota_geral=ord_nota,
            status=_status(ord_nota),
        ),
        ScorecardRow(
            source="esp_events.csv",
            completude=esp_completude,
            consistencia=esp_consistencia,
            temporalidade=esp_temporalidade,
            granularidade=esp_granularidade,
            nota_geral=esp_nota,
            status=_status(esp_nota),
        ),
        ScorecardRow(
            source="subscriptions.csv",
            completude=sub_completude,
            consistencia=sub_consistencia,
            temporalidade=sub_temporalidade,
            granularidade=sub_granularidade,
            nota_geral=sub_nota,
            status=_status(sub_nota),
        ),
    ]
