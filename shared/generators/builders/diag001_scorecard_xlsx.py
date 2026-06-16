"""Entregável 2 XLSX — Data Quality Scorecard spreadsheet builder."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .diag001_models import ScorecardResult


def build(scorecard_result: ScorecardResult, output_path: Path) -> Path:
    """Write scorecard data to an XLSX file with two sheets.

    Sheets:
        Scorecard — one row per source × dimension (raw scores)
        Resumo    — one row per source (composite score + status)
    """
    scorecard_rows = []
    for sr in scorecard_result.sources:
        for dim_name, dim in sr.dimensions.items():
            scorecard_rows.append({
                "fonte": sr.source_name,
                "dimensão": dim_name.replace("_", " ").title(),
                "nota (0–100)": round(dim.score, 1),
                "peso": round(dim.weight, 2),
                "contribuição": round(dim.score * dim.weight, 1),
                "justificativa": dim.justification,
            })

    resumo_rows = [
        {
            "fonte": sr.source_name,
            "nota composta": round(sr.composite_score, 1),
            "status": sr.status,
        }
        for sr in scorecard_result.sources
    ]
    resumo_rows.append({
        "fonte": "ENGAGEMENT (média)",
        "nota composta": round(scorecard_result.engagement_composite, 1),
        "status": (
            "ok" if scorecard_result.engagement_composite >= 85
            else "warning" if scorecard_result.engagement_composite >= 65
            else "blocked"
        ),
    })

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        pd.DataFrame(scorecard_rows).to_excel(writer, sheet_name="Scorecard", index=False)
        pd.DataFrame(resumo_rows).to_excel(writer, sheet_name="Resumo", index=False)

    return output_path
