"""Entregável 3 — Viability Assessment builder."""

from __future__ import annotations

import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from .diag001_models import EngagementConfig, ViabilityEntry, ViabilityResult
from .diag001_vertical_config import VerticalConfig

_TEMPLATES_DIR = Path(__file__).parents[2] / "templates" / "diag001"


def build(
    case_id: str,
    config: VerticalConfig,
    engagement: EngagementConfig,
    quality_report: dict,
) -> ViabilityResult:
    """Apply ICP-specific viability rules and render Entregável 3.

    The Markdown output is embedded in the master PDF rather than compiled
    independently, but the viability.json is always written.
    """
    task_entries: dict[str, ViabilityEntry] = {}
    for task_def in config.catalog_tasks:
        task_entries[task_def.task_id] = ViabilityEntry(
            task_id=task_def.task_id,
            task_name=task_def.task_name,
            status="green",
            unmet_preconditions=[],
            remediation_effort="Pode iniciar em 2–4 semanas após confirmação de dados",
        )

    for rule in config.viability_rules:
        if rule.task_id not in task_entries:
            continue

        entry = task_entries[rule.task_id]
        metric_val = float(quality_report.get(rule.metric, 1.0 if rule.operator != "==" else 1.0))

        triggered = False
        if rule.operator == "<" and metric_val < rule.threshold:
            triggered = True
        elif rule.operator == "==" and metric_val == rule.threshold:
            triggered = True
        elif rule.operator == ">" and metric_val > rule.threshold:
            triggered = True

        if triggered:
            if rule.result_status == "red" or entry.status == "green":
                entry.status = rule.result_status
            entry.blocking_signals.append(rule.blocking_signal)
            if rule.unmet_precondition not in entry.unmet_preconditions:
                entry.unmet_preconditions.append(rule.unmet_precondition)
            if rule.result_status == "red":
                entry.remediation_effort = "Remediação necessária antes de iniciar — ver Entregável 4"
            elif entry.status == "yellow":
                entry.remediation_effort = "Pode iniciar com escopo limitado; remediação recomendada"

    tasks = list(task_entries.values())

    if len(tasks) < 3:
        print(f"  [WARN] [{case_id}] Viability matrix has fewer than 3 tasks ({len(tasks)}). "
              "Review catalog_tasks for this vertical.")

    all_red = all(t.status == "red" for t in tasks)

    out_dir = Path(f"cases/{case_id}/outputs/diag001")
    out_dir.mkdir(parents=True, exist_ok=True)

    result = ViabilityResult(
        case_id=case_id,
        vertical=engagement.vertical,
        declared_objective=engagement.declared_objective,
        tasks=tasks,
        has_consultoria_recommendation=all_red,
    )

    viability_data = {
        "case_id": case_id,
        "generated_at": result.generated_at,
        "vertical": result.vertical,
        "declared_objective": result.declared_objective,
        "tasks": [
            {
                "task_id": t.task_id,
                "task_name": t.task_name,
                "status": t.status,
                "unmet_preconditions": t.unmet_preconditions,
                "remediation_effort": t.remediation_effort,
                "blocking_signals": t.blocking_signals,
            }
            for t in tasks
        ],
    }
    with open(out_dir / "viability.json", "w", encoding="utf-8") as f:
        json.dump(viability_data, f, indent=2, ensure_ascii=False)

    env = Environment(loader=FileSystemLoader(str(_TEMPLATES_DIR)), autoescape=False)
    template = env.get_template("03_viability.md.j2")
    rendered = template.render(viability=result, config=config)
    md_path = out_dir / "03_viability.md"
    md_path.write_text(rendered, encoding="utf-8")

    return result
