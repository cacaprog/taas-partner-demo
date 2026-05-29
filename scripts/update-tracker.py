#!/usr/bin/env python3
"""Case tracker — state machine, alert evaluation, and YAML updates.

Usage:
  python scripts/update-tracker.py                          # evaluate all cases, print alerts
  python scripts/update-tracker.py --case-id dp-pet-001     # evaluate single case
  python scripts/update-tracker.py --case-id dp-pet-001 --task-id DIAG-001 --set-status delivered
  python scripts/update-tracker.py --case-id dp-pet-001 --set-status ACTIVE
  python scripts/update-tracker.py --case-id dp-pet-001 --clear-alert DATA_DELAY
"""

import argparse
import json
import os
import sys
import tempfile
from datetime import date, datetime, timedelta
from pathlib import Path

import yaml

TRACKER_PATH = Path("tracker/cases.yaml")

# ─────────────────────────────────────────────
#  State Machine
# ─────────────────────────────────────────────

CASE_TRANSITIONS = {
    "ONBOARDING": ["ACTIVE"],
    "ACTIVE": ["DELIVERY", "ON_HOLD"],
    "ON_HOLD": ["ACTIVE"],
    "DELIVERY": ["CASE_CLOSED", "ACTIVE"],
    "CASE_CLOSED": [],
}

TASK_TRANSITIONS = {
    "pending": ["in_progress"],
    "in_progress": ["delivered", "blocked"],
    "blocked": ["in_progress", "delivered"],
    "delivered": ["blocked"],
}


def is_valid_case_transition(current: str, target: str) -> bool:
    return target in CASE_TRANSITIONS.get(current, [])


def is_valid_task_transition(current: str, target: str) -> bool:
    return target in TASK_TRANSITIONS.get(current, [])


# ─────────────────────────────────────────────
#  Alert Rules
# ─────────────────────────────────────────────

def _is_business_day(d: date) -> bool:
    return d.weekday() < 5


def _business_days_between(start: date, end: date) -> int:
    delta = (end - start).days
    return sum(1 for i in range(delta) if _is_business_day(start + timedelta(days=i)))


def evaluate_alerts(case: dict, base_dir: Path = Path(".")) -> list[dict]:
    """Evaluate all 5 alert rules for a case. Returns list of new alert dicts."""
    alerts = []
    today = date.today()
    case_id = case["id"]

    # ── DATA_DELAY ─────────────────────────────────────────────────────────────
    if case["status"] == "ONBOARDING" and not case.get("data_received_at"):
        created_at = date.fromisoformat(str(case.get("created_at", today)))
        if _business_days_between(created_at, today) > 2:
            alerts.append(_make_alert(case_id, "DATA_DELAY",
                                       "Dados não recebidos após 2 dias úteis do kickoff"))

    # ── DEADLINE_RISK ──────────────────────────────────────────────────────────
    for task in case.get("tasks", []):
        if task["status"] not in ["delivered"] and task.get("deadline"):
            deadline = date.fromisoformat(str(task["deadline"]))
            days_left = _business_days_between(today, deadline)
            if 0 <= days_left <= 2:
                alerts.append(_make_alert(
                    case_id, "DEADLINE_RISK",
                    f"Task {task['id']} tem deadline em {days_left} dia(s) útil(is)",
                ))

    # ── KICKOFF_TRIGGER ────────────────────────────────────────────────────────
    diag_task = next((t for t in case.get("tasks", []) if t["id"] == "DIAG-001"), None)
    if diag_task and diag_task["status"] == "delivered" and diag_task.get("delivered_at"):
        alerts.append(_make_alert(case_id, "KICKOFF_TRIGGER",
                                   "DIAG-001 entregue — agendar kickoff do case principal"))

    # ── HANDOFF_TRIGGER ────────────────────────────────────────────────────────
    main_tasks = [t for t in case.get("tasks", []) if t["id"] != "DIAG-001"]
    if main_tasks and all(t["status"] == "delivered" for t in main_tasks):
        alerts.append(_make_alert(case_id, "HANDOFF_TRIGGER",
                                   "Todos os tasks principais entregues — preparar handoff"))

    # ── QA_FAILED ──────────────────────────────────────────────────────────────
    qa_dir = base_dir / "cases" / case_id / "qa"
    if qa_dir.exists():
        for report_file in qa_dir.glob("gate*_report.json"):
            try:
                with open(report_file) as f:
                    report = json.load(f)
                if report.get("status") == "BLOCKED":
                    gate_n = report.get("gate", "?")
                    alerts.append(_make_alert(
                        case_id, "QA_FAILED",
                        f"Gate {gate_n} BLOCKED — {', '.join(report.get('blocking_issues', []))}",
                    ))
            except Exception:
                pass

    return alerts


def _make_alert(case_id: str, alert_type: str, message: str) -> dict:
    now = datetime.now().isoformat()
    return {
        "id": f"{case_id}-{alert_type}-{date.today().strftime('%Y%m%d')}",
        "type": alert_type,
        "message": message,
        "created_at": now,
        "resolved_at": None,
    }


# ─────────────────────────────────────────────
#  YAML I/O (atomic write)
# ─────────────────────────────────────────────

def load_tracker(path: Path = TRACKER_PATH) -> dict:
    with open(path) as f:
        return yaml.safe_load(f)


def save_tracker(data: dict, path: Path = TRACKER_PATH) -> None:
    """Write atomically: write to temp file, then rename."""
    dir_ = path.parent
    dir_.mkdir(parents=True, exist_ok=True)
    tmp = tempfile.NamedTemporaryFile(
        mode="w", dir=dir_, suffix=".tmp", delete=False, encoding="utf-8"
    )
    try:
        yaml.dump(data, tmp, default_flow_style=False, allow_unicode=True, sort_keys=False)
        tmp.close()
        os.replace(tmp.name, path)
    except Exception:
        tmp.close()
        os.unlink(tmp.name)
        raise


# ─────────────────────────────────────────────
#  Case Closed Guard
# ─────────────────────────────────────────────

def check_learning_record(case_id: str, base_dir: Path = Path(".")) -> None:
    """Raise SystemExit if learning_record.md is missing or incomplete."""
    record_path = base_dir / "cases" / case_id / "feedback" / "learning_record.md"
    if not record_path.exists():
        print(f"[ERROR] CASE_CLOSED requires completed learning_record.md "
              f"at cases/{case_id}/feedback/learning_record.md", file=sys.stderr)
        sys.exit(1)
    content = record_path.read_text(encoding="utf-8")
    if len(content) < 500:
        print(f"[ERROR] CASE_CLOSED requires learning_record.md > 500 bytes "
              f"(current: {len(content)} bytes)", file=sys.stderr)
        sys.exit(1)
    if "## 5." not in content:
        print("[ERROR] CASE_CLOSED requires learning_record.md to contain "
              "'## 5.' (catalog updates section)", file=sys.stderr)
        sys.exit(1)


# ─────────────────────────────────────────────
#  Alert De-duplication
# ─────────────────────────────────────────────

def _merge_alerts(existing: list, new_alerts: list) -> list:
    """Add new alerts, skipping types already present (not yet resolved)."""
    existing_types = {a["type"] for a in existing if not a.get("resolved_at")}
    merged = list(existing)
    for alert in new_alerts:
        if alert["type"] not in existing_types:
            merged.append(alert)
            print(f"[ALERT] {alert['type']}: {alert['message']}")
    return merged


# ─────────────────────────────────────────────
#  Main Logic
# ─────────────────────────────────────────────

def run_update(case_id=None, task_id=None, set_status=None,
               set_delivered=False, clear_alert=None,
               tracker_path=TRACKER_PATH, base_dir=Path(".")):
    data = load_tracker(tracker_path)
    cases = data.get("cases", [])
    changed = False

    for case in cases:
        if case_id and case["id"] != case_id:
            continue

        # ── set-status ───────────────────────────────────────────────────────
        if set_status and not task_id:
            if set_status == "CASE_CLOSED":
                check_learning_record(case["id"], base_dir)
            if not is_valid_case_transition(case["status"], set_status):
                print(f"[ERROR] Invalid transition {case['status']} → {set_status} "
                      f"for case {case['id']}", file=sys.stderr)
                sys.exit(1)
            print(f"[UPDATED] {case['id']}: status {case['status']} → {set_status}")
            case["status"] = set_status
            if set_status == "CASE_CLOSED":
                case["closed_at"] = date.today().isoformat()
            changed = True

        # ── set-status for a task ────────────────────────────────────────────
        if set_status and task_id:
            for task in case.get("tasks", []):
                if task["id"] != task_id:
                    continue
                if not is_valid_task_transition(task["status"], set_status):
                    print(f"[ERROR] Invalid task transition {task['status']} → {set_status} "
                          f"for task {task_id}", file=sys.stderr)
                    sys.exit(1)
                print(f"[UPDATED] {case['id']}/{task_id}: status {task['status']} → {set_status}")
                task["status"] = set_status
                if set_status == "in_progress" and not task.get("started_at"):
                    task["started_at"] = date.today().isoformat()
                changed = True

        # ── set-delivered ────────────────────────────────────────────────────
        if set_delivered and task_id:
            for task in case.get("tasks", []):
                if task["id"] != task_id:
                    continue
                task["status"] = "delivered"
                task["delivered_at"] = date.today().isoformat()
                print(f"[UPDATED] {case['id']}/{task_id}: marked delivered")
                changed = True

        # ── clear-alert ──────────────────────────────────────────────────────
        if clear_alert:
            before = len(case.get("alerts", []))
            case["alerts"] = [a for a in case.get("alerts", []) if a["type"] != clear_alert]
            after = len(case["alerts"])
            if before != after:
                print(f"[CLEARED] {case['id']}: alert {clear_alert} removed")
                changed = True

        # ── re-evaluate alerts ───────────────────────────────────────────────
        new_alerts = evaluate_alerts(case, base_dir)
        case["alerts"] = _merge_alerts(case.get("alerts", []), new_alerts)
        if new_alerts:
            changed = True

    if changed:
        save_tracker(data, tracker_path)

    return data


# ─────────────────────────────────────────────
#  CLI
# ─────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Case tracker — update state and evaluate alerts")
    parser.add_argument("--case-id", help="Target case ID (e.g. dp-pet-001)")
    parser.add_argument("--task-id", help="Target task ID (e.g. DIAG-001)")
    parser.add_argument("--set-status", help="New status for case or task")
    parser.add_argument("--set-delivered", action="store_true",
                        help="Mark task as delivered (shorthand for --set-status delivered)")
    parser.add_argument("--clear-alert", help="Alert type to clear (e.g. DATA_DELAY)")
    args = parser.parse_args()

    run_update(
        case_id=args.case_id,
        task_id=args.task_id,
        set_status=args.set_status,
        set_delivered=args.set_delivered,
        clear_alert=args.clear_alert,
    )


if __name__ == "__main__":
    main()
