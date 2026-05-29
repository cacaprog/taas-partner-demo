from __future__ import annotations
import json
from pathlib import Path


def _case_dir(case_id: str) -> Path:
    return Path(__file__).parents[3] / "cases" / case_id


def _read_json(path: Path) -> dict | None:
    if not path.exists():
        return None
    with open(path) as f:
        return json.load(f)


def read_gate1_report(case_id: str) -> dict | None:
    return _read_json(_case_dir(case_id) / "qa" / "gate1_report.json")


def read_gate3_report(case_id: str) -> dict | None:
    return _read_json(_case_dir(case_id) / "qa" / "gate3_report.json")


def read_gate4_report(case_id: str) -> dict | None:
    return _read_json(_case_dir(case_id) / "qa" / "gate4_report.json")


def read_metrics_json(case_id: str) -> dict | None:
    return _read_json(_case_dir(case_id) / "qa" / "metrics.json")


def read_scorecard_json(case_id: str) -> dict | None:
    return _read_json(_case_dir(case_id) / "outputs" / "scorecard.json")
