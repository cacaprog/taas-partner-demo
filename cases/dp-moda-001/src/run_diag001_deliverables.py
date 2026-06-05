#!/usr/bin/env python3
"""Run DIAG-001 deliverables for DP-MODA-001."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parents[3]))
from shared.pipeline.diag001_deliverables import run

if __name__ == "__main__":
    run(
        case_id="dp-moda-001",
        vertical="ecommerce-moda",
        engagement_config={"dpa_confirmed": True},
    )
