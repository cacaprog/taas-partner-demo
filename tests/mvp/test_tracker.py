"""Tracker state machine and alert rule tests."""

import json
import tempfile
from datetime import date, timedelta
from pathlib import Path

import pytest
import yaml


# ──────────────────────────────────────────────────────────────
#  Fixtures
# ──────────────────────────────────────────────────────────────

def _make_case(case_id="dp-pet-001", status="ONBOARDING", task_status="pending",
               diag_status="pending", diag_delivered_at=None, data_received_at=None,
               created_at=None, deadline_days_from_now=30):
    today = date.today()
    deadline = (today + timedelta(days=deadline_days_from_now)).isoformat()
    diag_deadline = (today + timedelta(days=deadline_days_from_now)).isoformat()
    return {
        "id": case_id,
        "vertical": "ecommerce-pet",
        "client_slug": "pet-client-001",
        "status": status,
        "tasks": [
            {
                "id": "DIAG-001",
                "status": diag_status,
                "started_at": None,
                "deadline": diag_deadline,
                "delivered_at": diag_delivered_at,
                "depends_on": None,
            },
            {
                "id": "RETEN-001",
                "status": task_status,
                "started_at": None,
                "deadline": deadline,
                "delivered_at": None,
                "depends_on": "DIAG-001",
            },
        ],
        "payment": {},
        "alerts": [],
        "notes": "",
        "created_at": (created_at or (today - timedelta(days=5)).isoformat()),
        "data_received_at": data_received_at,
        "closed_at": None,
    }


# ──────────────────────────────────────────────────────────────
#  Import helpers
# ──────────────────────────────────────────────────────────────

def _import_tracker_functions():
    import importlib.util, sys
    spec = importlib.util.spec_from_file_location(
        "update_tracker",
        "scripts/update-tracker.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ──────────────────────────────────────────────────────────────
#  Alert Rule Tests
# ──────────────────────────────────────────────────────────────

def test_data_delay_fires_when_no_data_after_2_days():
    t = _import_tracker_functions()
    today = date.today()
    case = _make_case(created_at=(today - timedelta(days=3)).isoformat(),
                      data_received_at=None, status="ONBOARDING")
    alerts = t.evaluate_alerts(case, base_dir=Path("."))
    types = [a["type"] for a in alerts]
    assert "DATA_DELAY" in types


def test_data_delay_does_not_fire_when_data_received():
    t = _import_tracker_functions()
    today = date.today()
    case = _make_case(created_at=(today - timedelta(days=3)).isoformat(),
                      data_received_at=today.isoformat(), status="ONBOARDING")
    alerts = t.evaluate_alerts(case, base_dir=Path("."))
    types = [a["type"] for a in alerts]
    assert "DATA_DELAY" not in types


def test_deadline_risk_fires_within_2_days():
    t = _import_tracker_functions()
    case = _make_case(task_status="in_progress", deadline_days_from_now=1)
    alerts = t.evaluate_alerts(case, base_dir=Path("."))
    types = [a["type"] for a in alerts]
    assert "DEADLINE_RISK" in types


def test_deadline_risk_does_not_fire_with_time_to_spare():
    t = _import_tracker_functions()
    case = _make_case(task_status="in_progress", deadline_days_from_now=10)
    alerts = t.evaluate_alerts(case, base_dir=Path("."))
    types = [a["type"] for a in alerts]
    assert "DEADLINE_RISK" not in types


def test_kickoff_trigger_fires_when_diag_delivered():
    t = _import_tracker_functions()
    today = date.today().isoformat()
    case = _make_case(diag_status="delivered", diag_delivered_at=today)
    alerts = t.evaluate_alerts(case, base_dir=Path("."))
    types = [a["type"] for a in alerts]
    assert "KICKOFF_TRIGGER" in types


def test_kickoff_trigger_does_not_fire_when_diag_pending():
    t = _import_tracker_functions()
    case = _make_case(diag_status="pending", diag_delivered_at=None)
    alerts = t.evaluate_alerts(case, base_dir=Path("."))
    types = [a["type"] for a in alerts]
    assert "KICKOFF_TRIGGER" not in types


def test_handoff_trigger_fires_when_all_main_tasks_delivered():
    t = _import_tracker_functions()
    today = date.today().isoformat()
    case = _make_case(task_status="delivered")
    # Mark DIAG-001 as delivered too
    case["tasks"][0]["status"] = "delivered"
    case["tasks"][0]["delivered_at"] = today
    case["tasks"][1]["delivered_at"] = today
    alerts = t.evaluate_alerts(case, base_dir=Path("."))
    types = [a["type"] for a in alerts]
    assert "HANDOFF_TRIGGER" in types


def test_qa_failed_fires_when_gate_report_blocked(tmp_path):
    t = _import_tracker_functions()
    case = _make_case()
    # Create a fake BLOCKED gate report
    qa_dir = tmp_path / "cases" / "dp-pet-001" / "qa"
    qa_dir.mkdir(parents=True)
    gate_report = {"status": "BLOCKED", "gate": 1}
    with open(qa_dir / "gate1_report.json", "w") as f:
        json.dump(gate_report, f)
    alerts = t.evaluate_alerts(case, base_dir=tmp_path)
    types = [a["type"] for a in alerts]
    assert "QA_FAILED" in types


def test_qa_failed_does_not_fire_when_no_blocked_reports(tmp_path):
    t = _import_tracker_functions()
    case = _make_case()
    qa_dir = tmp_path / "cases" / "dp-pet-001" / "qa"
    qa_dir.mkdir(parents=True)
    gate_report = {"status": "PASSED", "gate": 1}
    with open(qa_dir / "gate1_report.json", "w") as f:
        json.dump(gate_report, f)
    alerts = t.evaluate_alerts(case, base_dir=tmp_path)
    types = [a["type"] for a in alerts]
    assert "QA_FAILED" not in types


# ──────────────────────────────────────────────────────────────
#  State Machine Tests
# ──────────────────────────────────────────────────────────────

def test_valid_case_transition_onboarding_to_active():
    t = _import_tracker_functions()
    assert t.is_valid_case_transition("ONBOARDING", "ACTIVE") is True


def test_valid_case_transition_active_to_delivery():
    t = _import_tracker_functions()
    assert t.is_valid_case_transition("ACTIVE", "DELIVERY") is True


def test_invalid_case_transition_onboarding_to_closed():
    t = _import_tracker_functions()
    assert t.is_valid_case_transition("ONBOARDING", "CASE_CLOSED") is False


def test_invalid_case_transition_closed_to_active():
    t = _import_tracker_functions()
    assert t.is_valid_case_transition("CASE_CLOSED", "ACTIVE") is False


def test_valid_task_transitions():
    t = _import_tracker_functions()
    assert t.is_valid_task_transition("pending", "in_progress") is True
    assert t.is_valid_task_transition("in_progress", "delivered") is True
    assert t.is_valid_task_transition("delivered", "blocked") is True


def test_invalid_task_transition_pending_to_delivered():
    t = _import_tracker_functions()
    assert t.is_valid_task_transition("pending", "delivered") is False
