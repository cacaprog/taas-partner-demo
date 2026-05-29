#!/usr/bin/env python3
"""Run DIAG-001 for DP-SAAS-001."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parents[4]))
from shared.pipeline.diag001 import run

if __name__ == "__main__":
    run(case_id="dp-saas-001", vertical="b2b-saas")
