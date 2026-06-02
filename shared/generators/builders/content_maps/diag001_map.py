"""Content map for DIAG-001 (Data Diagnostics) — Universal Output Template.

Reads pipeline artifacts for a given case and returns a fully-populated
ReportContext ready for template rendering.
"""

from __future__ import annotations

import json
from pathlib import Path

from shared.generators.builders.content_maps import REGISTRY, TaskContentMap
from shared.generators.readers.cases_reader import get_case
from shared.generators.report_models import (
    ActionRow,
    DownloadButton,
    InsightBlockA,
    InsightBlockB,
    MetricBox,
    PanelActions,
    PanelData,
    PanelInsights,
    PanelVerdict,
    PerformanceItem,
    PredictorBar,
    ReportContext,
)

# Base path for cases directory — same depth as aquis001_map.py
_CASES_DIR = Path(__file__).parents[4] / "cases"


class DIAG001ContentMap:
    """Content map for DIAG-001: Data Diagnostics task."""

    task_id = "DIAG-001"
    supported_icps = ["b2b_saas", "ecommerce"]

    def build(self, case_id: str) -> ReportContext:
        """Read pipeline artifacts for *case_id* and return a ReportContext."""
        case = get_case(case_id)
        vertical = case.get("vertical", "b2b-saas")
        icp: str = "b2b_saas" if "saas" in vertical else "ecommerce"
        client_name: str = case.get("client_slug", case_id)

        case_dir = _CASES_DIR / case_id

        # --- Read gate1_report.json ---
        gate1_path = case_dir / "qa" / "gate1_report.json"
        with open(gate1_path) as f:
            gate1 = json.load(f)
        gate1_status: str = gate1.get("status", "UNKNOWN")
        checks: list[dict] = gate1.get("checks", [])

        # --- Read scorecard.json ---
        sc_path = case_dir / "outputs" / "scorecard.json"
        with open(sc_path) as f:
            sc = json.load(f)
        total_rows: int = sc.get("quality_metrics", {}).get("total_rows", 0)

        # --- Read viability.json ---
        via_path = case_dir / "outputs" / "diag001" / "viability.json"
        with open(via_path) as f:
            via = json.load(f)
        tasks: list[dict] = via.get("tasks", [])

        viable_count = sum(1 for t in tasks if t["status"] == "green")
        conditional_count = sum(1 for t in tasks if t["status"] == "yellow")
        blocked_count = sum(1 for t in tasks if t["status"] == "red")
        total_tasks = len(tasks)

        model_date: str = via.get("generated_at", "")[:10]

        # --- Panel 01: Verdict ---
        if conditional_count > 0:
            cond_suffix = f"{conditional_count} com condicionantes a remediar."
        else:
            cond_suffix = "Remediação mínima necessária."
        verdict_headline = f"{viable_count} de {total_tasks} tarefas viáveis imediatamente. {cond_suffix}"

        health_score = "8/10" if gate1_status == "PASSED" else "4/10"
        panel_verdict = PanelVerdict(
            headline=verdict_headline,
            metrics=[
                MetricBox(
                    label="Score de Qualidade",
                    value=health_score,
                    accent="blue" if gate1_status == "PASSED" else "amber",
                ),
                MetricBox(label="Tarefas Viáveis", value=str(viable_count), accent="blue"),
                MetricBox(
                    label="Condicionais",
                    value=str(conditional_count),
                    accent="amber" if conditional_count > 0 else "neutral",
                ),
                MetricBox(
                    label="Lacunas Críticas",
                    value=str(blocked_count) if blocked_count > 0 else "0",
                    accent="gray",
                ),
            ],
        )

        # --- Panel 02: Insights ---
        first_conditional = next(
            (t for t in tasks if t["status"] in ("yellow", "red")), None
        )
        if first_conditional:
            raw_signals = first_conditional.get(
                "blocking_signals",
                first_conditional.get("unmet_preconditions", ["Dados insuficientes"]),
            )
            signals_text = "; ".join(raw_signals) if raw_signals else "Dados insuficientes"
            gap_desc = (
                f"Tarefa '{first_conditional['task_name']}' requer remediação: {signals_text}"
            )
            impact_desc = (
                f"Sem remediação, {first_conditional['task_id']} não pode iniciar no prazo previsto."
            )
        else:
            gap_desc = "Todos os dados atendem aos critérios mínimos de qualidade."
            impact_desc = "Todas as tarefas contratadas podem iniciar imediatamente."

        predictors = [
            PredictorBar(
                label=c["name"].replace("_", " ").title(),
                relative_importance=0.9 if c["passed"] else 0.3,
            )
            for c in checks[:3]
        ]
        perf_items = [
            PerformanceItem(label="Registros analisados", value=str(total_rows), benchmark=None),
            PerformanceItem(label="Status Gate 1", value=gate1_status, benchmark=None),
        ]

        panel_insights = PanelInsights(
            block_a=InsightBlockA(gap_description=gap_desc, impact_description=impact_desc),
            block_b=InsightBlockB(
                predictors=predictors,
                performance_items=perf_items,
                calibration_note=None,
            ),
        )

        # --- Panel 03: Actions ---
        rows: list[ActionRow] = []
        for t in tasks:
            if t["status"] == "green":
                rows.append(
                    ActionRow(
                        tier_label="VIÁVEL",
                        count=None,
                        role="Equipe técnica",
                        action=f"Iniciar {t['task_id']}",
                        deadline="imediato",
                        color_tier="blue",
                        urgency_tag=None,
                        automation_restriction=False,
                    )
                )
            elif t["status"] == "yellow":
                rows.append(
                    ActionRow(
                        tier_label="CONDICIONAL",
                        count=None,
                        role="Equipe técnica",
                        action=f"Remediar dados antes de {t['task_id']}",
                        deadline="2–4 semanas",
                        color_tier="amber",
                        urgency_tag=None,
                        automation_restriction=False,
                    )
                )
            elif t["status"] == "red":
                rows.append(
                    ActionRow(
                        tier_label="BLOQUEADO",
                        count=None,
                        role="—",
                        action=f"{t['task_id']} bloqueado — remediar antes de iniciar",
                        deadline="—",
                        color_tier="gray",
                        urgency_tag=None,
                        automation_restriction=False,
                    )
                )
        rows = rows[:4]  # max 4

        panel_actions = PanelActions(rows=rows)

        # --- Panel 04: Data ---
        panel_data = PanelData(
            record_count=total_rows,
            record_type="registros analisados",
            integration_target="HubSpot",
            model_date=model_date,
            lgpd_note="Dados tratados conforme a LGPD. Acesso restrito à equipe autorizada.",
            buttons=[
                DownloadButton(
                    label="Relatório (.pdf)",
                    action="diag001/diag001_master.pdf",
                    is_primary=True,
                ),
                DownloadButton(
                    label="Scorecard (.xlsx)",
                    action="diag001/02_scorecard.xlsx",
                    is_primary=False,
                ),
                DownloadButton(
                    label="Roadmap de Remediação (.pdf)",
                    action="diag001/04_roadmap.pdf",
                    is_primary=False,
                ),
            ],
        )

        return ReportContext(
            client_name=client_name,
            task_id="DIAG-001",
            task_title="Diagnóstico de Dados",
            icp=icp,
            model_date=model_date,
            panel_verdict=panel_verdict,
            panel_insights=panel_insights,
            panel_actions=panel_actions,
            panel_data=panel_data,
        )


# Register this content map in the global registry
REGISTRY["DIAG-001"] = DIAG001ContentMap()
