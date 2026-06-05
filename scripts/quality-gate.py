#!/usr/bin/env python3
"""Generic QA gate runner CLI."""

import argparse
import json
import sys
from pathlib import Path

VALID_CASES = ["dp-pet-001", "dp-moda-001", "dp-saas-001"]
VALID_GATES = [1, 2, 3, 4]


def main():
    parser = argparse.ArgumentParser(description="Run a QA gate for a Design Partner case")
    parser.add_argument("--case-id", required=True, choices=VALID_CASES)
    parser.add_argument("--gate", required=True, type=int, choices=VALID_GATES)
    parser.add_argument("--task-id", default=None, help="Task ID (required for gates 2, 3, 4)")
    parser.add_argument("--check-diag001", action="store_true",
                        help="Run DIAG-001 deliverables completeness check (all cases)")
    args = parser.parse_args()

    if args.check_diag001:
        _check_all_diag001_deliverables()
        return

    if args.gate in (2, 3, 4) and not args.task_id:
        print(f"[ERROR] --task-id is required for gate {args.gate}", file=sys.stderr)
        sys.exit(1)

    try:
        report = _run_gate(args.case_id, args.gate, args.task_id)
    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(2)

    _check_handoff_deadline(args.case_id)

    print(json.dumps(report, indent=2))
    sys.exit(2 if report.get("status") == "BLOCKED" else 0)


def _check_all_diag001_deliverables() -> None:
    from shared.validators.gate4 import check_diag001_deliverables
    any_blocked = False
    for case_id in VALID_CASES:
        result = check_diag001_deliverables(case_id)
        status = result["status"]
        print(f"[DIAG-001 Check] {case_id}: {status}")
        for finding in result["findings"]:
            print(f"  {'[BLOCKED]' if 'MISSING' in finding or 'FAILED' in finding else '[WARN]'} {finding}")
        _check_handoff_deadline(case_id)
        if status == "BLOCKED":
            any_blocked = True
    sys.exit(2 if any_blocked else 0)


def _check_handoff_deadline(case_id: str) -> None:
    meta_path = Path(f"cases/{case_id}/outputs/diag001/05_handoff_meta.json")
    if not meta_path.exists():
        return
    try:
        from shared.generators.builders.diag001_handoff import check_deadline
        if check_deadline(case_id):
            print(f"  [WARN] [{case_id}] Recording deadline passed without recording link — "
                  "use diag001_handoff.record_recording() to update.")
    except Exception:
        pass


def _run_gate(case_id: str, gate: int, task_id: str | None) -> dict:
    data_dir = f"cases/{case_id}/data/raw"
    if gate == 1:
        from shared.validators.gate1 import run_gate1
        return run_gate1(case_id, data_dir)
    elif gate == 2:
        from shared.validators.gate2 import run_gate2
        features_path = f"cases/{case_id}/data/processed/model_features.parquet"
        return run_gate2(case_id, task_id, features_path)
    elif gate == 3:
        from shared.validators.gate3 import run_gate3
        metrics_path = f"cases/{case_id}/models/metrics.json"
        return run_gate3(case_id, task_id, metrics_path)
    elif gate == 4:
        from shared.validators.gate4 import run_gate4
        return run_gate4(case_id, task_id)
    else:
        raise ValueError(f"Unknown gate: {gate}")


if __name__ == "__main__":
    main()
