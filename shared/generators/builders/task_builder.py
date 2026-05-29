from __future__ import annotations
from ..models import TaskSection
from ..readers.cases_reader import get_case
from .deliverable_builder import DeliverableBuilder
from .insights import diag_insights, reten_insights, aquis001_insights, aquis002_insights, expan001_insights
from .charts import diag_charts, reten_charts, aquis001_charts, aquis002_charts, expan001_charts

_TASK_LABELS = {
    "DIAG-001": "Diagnóstico de Dados",
    "RETEN-001": "Retenção de Clientes",
    "AQUIS-001": "Lead Scoring",
    "AQUIS-002": "Canais de Aquisição",
    "EXPAN-001": "Segmentação e LTV",
}

_YAML_TO_DASHBOARD_STATUS = {
    "completed": "ready",
    "in_progress": "in_progress",
    "pending": "pending",
    "blocked": "blocked",
    "delivered": "ready",
}

_BLOCKED_NOTE = "Este entregável está temporariamente em espera. Entraremos em contato em breve."


class TaskSectionBuilder:

    def __init__(self, case_id: str, contracted_tasks: list[str]):
        self.case_id = case_id
        self.contracted_tasks = contracted_tasks
        self._case = get_case(case_id)
        self._deliverable_builder = DeliverableBuilder(case_id)

    def build(self) -> list[TaskSection]:
        task_statuses = {t["id"]: t.get("status", "pending") for t in self._case.get("tasks", [])}
        sections = []
        for task_id in self.contracted_tasks:
            yaml_status = task_statuses.get(task_id, "pending")
            dash_status = _YAML_TO_DASHBOARD_STATUS.get(yaml_status, "pending")
            note = _BLOCKED_NOTE if dash_status == "blocked" else None
            deliverables = self._deliverable_builder.build(task_id, dash_status)
            insights = self._build_insights(task_id, dash_status)
            charts = self._build_charts(task_id, dash_status)
            sections.append(TaskSection(
                task_id=task_id,
                label=_TASK_LABELS.get(task_id, task_id),
                status=dash_status,
                status_note=note,
                insights=insights,
                deliverables=deliverables,
                charts=charts,
            ))
        return sections

    def _build_insights(self, task_id: str, status: str) -> list:
        if status != "ready":
            return []
        _builders = {
            "DIAG-001": diag_insights,
            "RETEN-001": reten_insights,
            "AQUIS-001": aquis001_insights,
            "AQUIS-002": aquis002_insights,
            "EXPAN-001": expan001_insights,
        }
        mod = _builders.get(task_id)
        if mod is None:
            return []
        try:
            return mod.build(self.case_id)
        except Exception:
            return []

    def _build_charts(self, task_id: str, status: str) -> list:
        if status != "ready":
            return []
        _builders = {
            "DIAG-001": diag_charts,
            "RETEN-001": reten_charts,
            "AQUIS-001": aquis001_charts,
            "AQUIS-002": aquis002_charts,
            "EXPAN-001": expan001_charts,
        }
        mod = _builders.get(task_id)
        if mod is None:
            return []
        try:
            return mod.build(self.case_id)
        except Exception:
            return []
