from __future__ import annotations
from ...models import InsightMetric
from ...readers.qa_readers import read_gate1_report, read_scorecard_json


def build(case_id: str) -> list[InsightMetric]:
    gate1 = read_gate1_report(case_id) or {}
    scorecard = read_scorecard_json(case_id) or {}

    checks = gate1.get("checks", [])
    passed = sum(1 for c in checks if c.get("passed"))
    total = len(checks)

    verdict = gate1.get("decision", scorecard.get("verdict", "APROVADO"))
    if "BLOQUEADO" in verdict.upper() or "BLOCKED" in verdict.upper():
        verdict_label = "Bloqueado"
        verdict_emphasis = "danger"
    elif "RESSALVA" in verdict.upper() or "CAVEAT" in verdict.upper():
        verdict_label = "Aprovado com ressalvas"
        verdict_emphasis = "warning"
    else:
        verdict_label = "Aprovado"
        verdict_emphasis = "positive"

    warnings = len(gate1.get("warnings", []))
    blocking = len(gate1.get("blocking_issues", []))

    # "sources" key doesn't exist in current pipeline output; fall back to the
    # diag_scorecard builder count rather than the number of gate1 checks.
    sources = scorecard.get("sources", [])
    if sources:
        sources_count = str(len(sources))
    else:
        try:
            from ..diag_scorecard import build as _sc_build
            sources_count = str(len(_sc_build(case_id)))
        except Exception:
            sources_count = str(total or "—")

    return [
        InsightMetric(
            label="Fontes avaliadas",
            value=sources_count,
            unit="fontes de dados",
            emphasis="neutral",
        ),
        InsightMetric(
            label="Decisão de viabilidade",
            value=verdict_label,
            unit=None,
            emphasis=verdict_emphasis,
        ),
        InsightMetric(
            label="Riscos identificados",
            value=str(warnings + blocking),
            unit="pontos de atenção",
            emphasis="warning" if (warnings + blocking) > 0 else "positive",
        ),
    ]
