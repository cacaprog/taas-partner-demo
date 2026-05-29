from __future__ import annotations
from ..models import TaskSection, InsightMetric


def build_overview(tasks: list) -> dict:
    """Build KPI cards and task summary cards from a list of TaskSection dicts."""
    kpi_cards: list[dict] = []
    task_summary_cards: list[dict] = []

    for task in tasks:
        task_id: str = task.get("task_id", "")
        label: str = task.get("label", task_id)
        status: str = task.get("status", "pending")
        insights: list[dict] = task.get("insights", [])
        href_anchor = "page-" + task_id.lower().replace("-", "")

        # KPI card: one per ready task, using the first InsightMetric
        if status == "ready" and insights:
            first: dict = insights[0]
            raw_value = first.get("value", "")
            emphasis = first.get("emphasis", "neutral")

            # Derive delta_direction from emphasis
            if emphasis == "positive":
                delta_direction = "positive"
            elif emphasis in ("warning", "danger"):
                delta_direction = "negative"
            else:
                delta_direction = "neutral"

            kpi_cards.append({
                "label": first.get("label", label),
                "value_str": str(raw_value),
                "delta_str": first.get("unit") or "",
                "delta_direction": delta_direction,
                "time_window": None,
                "source_label": label,
            })

        # Task summary card: one per task, all statuses
        kpi_primary: str | None = None
        delta: str | None = None
        if status == "ready" and insights:
            first_insight = insights[0]
            kpi_primary = str(first_insight.get("value", ""))
            unit = first_insight.get("unit")
            if unit:
                delta = unit

        task_summary_cards.append({
            "task_id": task_id,
            "label": label,
            "status": status,
            "kpi_primary": kpi_primary,
            "delta": delta,
            "href_anchor": href_anchor,
        })

    return {
        "kpi_cards": kpi_cards,
        "task_summary_cards": task_summary_cards,
    }
