from __future__ import annotations
import yaml
from pathlib import Path


def _load_cases_yaml() -> dict:
    path = Path(__file__).parents[3] / "tracker" / "cases.yaml"
    with open(path) as f:
        return yaml.safe_load(f)


def get_case(case_id: str) -> dict:
    data = _load_cases_yaml()
    for case in data.get("cases", []):
        if case["id"] == case_id:
            return case
    raise KeyError(f"Case '{case_id}' not found in tracker/cases.yaml")


def get_contracted_tasks(case_id: str) -> list[str]:
    case = get_case(case_id)
    return [t["id"] for t in case.get("tasks", [])]
