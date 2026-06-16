from __future__ import annotations
from datetime import date
from ..models import TimelineEvent
from ..readers.cases_reader import get_case


class TimelineEventBuilder:

    def __init__(self, case_id: str):
        self.case_id = case_id
        self._case = get_case(case_id)
        self._today = date.today()

    def build(self) -> list[TimelineEvent]:
        tasks = self._case.get("tasks", [])
        events: list[TimelineEvent] = []

        started_dates = [t.get("started_at") for t in tasks if t.get("started_at")]
        if started_dates:
            project_start = min(started_dates)
            events.append(TimelineEvent(
                phase="Início do Projeto",
                planned_date=project_start,
                actual_date=project_start,
                status="completed",
                note=None,
            ))

        for task in tasks:
            task_id = task.get("id", "")
            delivered = task.get("delivered_at")
            deadline = task.get("deadline")
            yaml_status = task.get("status", "pending")

            if delivered:
                status = "completed"
                note = None
            elif yaml_status == "in_progress":
                if deadline and self._is_overdue(deadline):
                    status = "overdue"
                    note = "Entrega em andamento — prazo revisado"
                else:
                    status = "in_progress"
                    note = None
            elif yaml_status in ("pending",):
                status = "upcoming"
                note = None
            elif yaml_status == "blocked":
                status = "overdue"
                note = "Aguardando dados da sua equipe"
            else:
                status = "upcoming"
                note = None

            display_date = delivered or deadline or "—"
            events.append(TimelineEvent(
                phase=self._task_phase_label(task_id),
                planned_date=deadline or "—",
                actual_date=delivered,
                status=status,
                note=note,
            ))

        return events

    def _is_overdue(self, deadline_str: str) -> bool:
        try:
            d = date.fromisoformat(str(deadline_str))
            return d < self._today
        except (ValueError, TypeError):
            return False

    def _task_phase_label(self, task_id: str) -> str:
        labels = {
            "DIAG-001": "Entrega DIAG-001",
            "RETEN-001": "Entrega RETEN-001",
            "AQUIS-001": "Entrega AQUIS-001",
            "AQUIS-002": "Entrega AQUIS-002",
            "EXPAN-001": "Entrega EXPAN-001",
        }
        return labels.get(task_id, task_id)
