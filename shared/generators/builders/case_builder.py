from __future__ import annotations
from ..models import CaseSummary
from ..readers.cases_reader import get_case, get_contracted_tasks

_VERTICAL_LABELS = {
    "ecommerce-pet": "E-commerce Pet",
    "ecommerce-moda": "E-commerce Moda",
    "b2b-saas": "B2B SaaS",
}

_STATUS_LABELS = {
    "ONBOARDING": "Onboarding",
    "DATA_RECEIVED": "Dados recebidos",
    "DIAG_IN_PROGRESS": "Diagnóstico em andamento",
    "DIAG_DELIVERED": "Diagnóstico entregue",
    "TASKS_KICKOFF": "Tasks iniciadas",
    "TASKS_IN_PROGRESS": "Tasks em andamento",
    "QA_REVIEW": "Revisão QA",
    "HANDOFF": "Handoff",
    "FEEDBACK_SCHEDULED": "Feedback agendado",
    "CASE_CLOSED": "Case concluído",
    "DATA_BLOCKED": "Aguardando dados",
    "QA_FAILED": "QA reprovado — retrabalho",
}


class CaseSummaryBuilder:

    def __init__(self, case_id: str):
        self.case_id = case_id

    def build(self) -> CaseSummary:
        case = get_case(self.case_id)
        vertical_raw = case.get("vertical", "")
        status_raw = case.get("status", "")

        tasks = case.get("tasks", [])
        started_dates = [t.get("started_at") for t in tasks if t.get("started_at")]
        project_start = min(started_dates) if started_dates else "—"

        return CaseSummary(
            case_id=self.case_id,
            vertical=_VERTICAL_LABELS.get(vertical_raw, vertical_raw.replace("-", " ").title()),
            status=_STATUS_LABELS.get(status_raw, status_raw),
            contracted_tasks=get_contracted_tasks(self.case_id),
            project_start=project_start,
            primary_contact="Cairo Cananéa, Conectivo",
        )
