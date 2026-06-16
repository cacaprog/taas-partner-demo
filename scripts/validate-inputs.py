#!/usr/bin/env python3
"""Run QA Gate 1 (Input Validation) for a Design Partner case."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

VALID_CASES = ["dp-pet-001", "dp-moda-001", "dp-saas-001"]


def main():
    parser = argparse.ArgumentParser(description="Run Gate 1 input validation for a case")
    parser.add_argument("--case-id", required=True, choices=VALID_CASES)
    args = parser.parse_args()

    data_dir = Path(f"cases/{args.case_id}/data/raw")
    if not data_dir.exists():
        print(json.dumps({"error": f"data/raw directory not found: {data_dir}"}), file=sys.stderr)
        sys.exit(1)

    try:
        from shared.validators.gate1 import run_gate1
        report = run_gate1(args.case_id, str(data_dir))
    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(2)

    print(json.dumps(report, indent=2))
    sys.exit(2 if report["status"] == "BLOCKED" else 0)


if __name__ == "__main__":
    main()
