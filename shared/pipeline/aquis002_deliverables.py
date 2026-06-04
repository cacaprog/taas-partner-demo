"""AQUIS-002 deliverables pipeline -- generates all 5 formal deliverables."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from shared.generators.builders.aquis002_budget_matrix import build as build_matrix
from shared.generators.builders.aquis002_cohort_curves import build as build_cohort_curves
from shared.generators.builders.aquis002_executive_report import build as build_report
from shared.generators.builders.aquis002_handoff_deck import build as build_handoff
from shared.generators.builders.aquis002_ltv_table import build as build_ltv_table
from shared.generators.builders.aquis002_models import (
    DeliverableManifest,
    EngagementConfig,
    ExceptionFlags,
    MissingInputDataError,
    InsufficientChannelDataError,
)
from shared.generators.builders.aquis002_pii_checker import check_pii
from shared.generators.builders.aquis002_vertical_config import get_config
from shared.generators.builders.aquis002_pdf_utils import count_pages


def _load_cohort_series(cohort_path: Path, ltv_path: Path, config):
    """Load processed parquet files and build CohortSeries list."""
    import pandas as pd
    from shared.generators.builders.aquis002_models import CohortSeries

    cohort_df = pd.read_parquet(cohort_path)
    ltv_df = pd.read_parquet(ltv_path)

    # Merge on channel
    merged = cohort_df.merge(ltv_df, on="channel", how="outer")

    series = []
    for _, row in merged.iterrows():
        channel = row["channel"]
        n = int(row.get("n_customers", 0) or 0)

        # Map D30/D90/D180/D365 → M1/M3/M6/M12
        def safe_float(val):
            try:
                v = float(val)
                return v if not (v != v) else None  # handle NaN
            except (TypeError, ValueError):
                return None

        ret_m1 = safe_float(row.get("retention_d30"))
        ret_m3 = safe_float(row.get("retention_d90"))
        ret_m6 = safe_float(row.get("retention_d180"))
        ret_m12 = safe_float(row.get("retention_d365"))

        # Revenue from LTV table (avg_ltv = proxy for total revenue per customer)
        avg_ltv = safe_float(row.get("avg_ltv"))

        # Simple linear interpolation for revenue windows from avg_ltv
        rev_m12 = avg_ltv
        rev_m6 = (avg_ltv * 0.55) if avg_ltv else None
        rev_m3 = (avg_ltv * 0.30) if avg_ltv else None
        rev_m1 = (avg_ltv * 0.12) if avg_ltv else None

        # Sufficient data: at least 2 non-None retention windows
        non_none = sum(1 for v in [ret_m1, ret_m3, ret_m6, ret_m12] if v is not None)
        has_sufficient = non_none >= 2

        series.append(CohortSeries(
            channel=channel,
            n_customers=n,
            retention_m1=ret_m1,
            retention_m3=ret_m3,
            retention_m6=ret_m6,
            retention_m12=ret_m12,
            revenue_m1=rev_m1,
            revenue_m3=rev_m3,
            revenue_m6=rev_m6,
            revenue_m12=rev_m12,
            has_sufficient_data=has_sufficient,
        ))

    return series


def run(
    case_id: str,
    vertical: str,
    engagement_config: dict | None = None,
    strict_page_limit: bool = False,
) -> DeliverableManifest:
    """Generate all five AQUIS-002 deliverables for a given case.

    Parameters
    ----------
    case_id:
        Case identifier matching an existing cases/ directory.
    vertical:
        ICP variant: "ecommerce", "ecommerce-pet", "ecommerce-moda", or "b2b-saas".
    engagement_config:
        Optional overrides for EngagementConfig fields.
    strict_page_limit:
        If True, raises an error when Entregavel 4 exceeds 15 pages.
    """
    config = get_config(vertical)

    defaults = dict(
        case_id=case_id,
        vertical=vertical,
        client_label=f"Cliente ({case_id})",
        analyst="Conectivo",
        engagement_date=datetime.now().strftime("%Y-%m-%d"),
    )
    if engagement_config:
        defaults.update(engagement_config)
    engagement = EngagementConfig(
        case_id=defaults["case_id"],
        vertical=defaults["vertical"],
        client_label=defaults["client_label"],
        analyst=defaults["analyst"],
        engagement_date=defaults["engagement_date"],
        cac_by_channel=defaults.get("cac_by_channel", {}),
        utm_coverage_pct=defaults.get("utm_coverage_pct"),
        monthly_investment_by_channel=defaults.get("monthly_investment_by_channel", {}),
    )

    case_root = Path(f"cases/{case_id}")
    processed_dir = case_root / "data" / "processed"
    output_dir = case_root / "outputs" / "aquis002"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Check preconditions
    cohort_path = processed_dir / "cohort_by_channel.parquet"
    ltv_path = processed_dir / "ltv_channel.parquet"
    for p in [cohort_path, ltv_path]:
        if not p.exists():
            raise MissingInputDataError(
                f"Required input not found: {p}. "
                "Run shared.pipeline.aquis002.run() first."
            )

    print(f"[AQUIS-002-DEL] {case_id}: loading cohort data...")
    cohort_series = _load_cohort_series(cohort_path, ltv_path, config)

    sufficient = [cs for cs in cohort_series if cs.has_sufficient_data]
    if len(sufficient) < 3:
        raise InsufficientChannelDataError(
            f"Only {len(sufficient)} channel(s) with sufficient data (need >= 3)."
        )

    # Compute exception flags
    from shared.generators.builders.aquis002_ltv_table import _derive_summaries
    summaries = _derive_summaries(cohort_series, engagement, config)

    exception_flags = ExceptionFlags(
        utm_coverage_low=(
            engagement.utm_coverage_pct is None
            or engagement.utm_coverage_pct < 0.70
        ),
        all_channels_ltv_below_cac=all(
            (s.ltv_cac_ratio is not None and s.ltv_cac_ratio < 1.0)
            or s.ltv_cac_ratio is None
            for s in summaries
            if not s.is_insufficient
        ),
    )

    generated_files = []

    # Entregavel 1 -- Cohort Curves
    print(f"[AQUIS-002-DEL] Building Entregavel 1: Cohort Curves...")
    xlsx1, pdf1 = build_cohort_curves(cohort_series, config, output_dir)
    generated_files.extend([xlsx1.name, pdf1.name])

    # Entregavel 2 -- LTV & Payback
    print(f"[AQUIS-002-DEL] Building Entregavel 2: LTV & Payback...")
    xlsx2, pdf2 = build_ltv_table(cohort_series, engagement, config, output_dir)
    generated_files.extend([xlsx2.name, pdf2.name])

    # Entregavel 3 -- Budget Matrix
    print(f"[AQUIS-002-DEL] Building Entregavel 3: Budget Matrix...")
    pdf3 = build_matrix(cohort_series, engagement, config, output_dir)
    generated_files.append(pdf3.name)

    # Entregavel 4 -- Executive Report
    print(f"[AQUIS-002-DEL] Building Entregavel 4: Executive Report...")
    pdf4 = build_report(engagement, summaries, exception_flags, config, output_dir, strict_page_limit)
    generated_files.append(pdf4.name)
    page_count_e4 = count_pages(pdf4) if pdf4.exists() else None
    page_limit_ok = (page_count_e4 <= 15) if page_count_e4 is not None else None

    # Entregavel 5 -- Handoff Deck
    print(f"[AQUIS-002-DEL] Building Entregavel 5: Handoff Deck...")
    pptx5, pdf5 = build_handoff(engagement, config, output_dir)
    generated_files.extend([pptx5.name, pdf5.name])

    # PII check
    print(f"[AQUIS-002-DEL] Running PII check...")
    pii_report = check_pii(output_dir)
    pii_status = "PASSED" if pii_report.passed else "FAILED"
    if not pii_report.passed:
        print(f"  [WARN] PII check FAILED: {len(pii_report.detections)} detection(s)")

    # Write manifest
    manifest = DeliverableManifest(
        case_id=case_id,
        vertical=vertical,
        pii_check=pii_status,
        pii_detections=[
            {"pattern_type": d.pattern_type, "location": d.location, "sample": d.sample}
            for d in pii_report.detections
        ],
        page_count_e4=page_count_e4,
        page_limit_e4_ok=page_limit_ok,
        exception_flags={
            "utm_coverage_low": exception_flags.utm_coverage_low,
            "all_channels_ltv_below_cac": exception_flags.all_channels_ltv_below_cac,
        },
        files=generated_files,
    )

    manifest_path = output_dir / "manifest.json"
    manifest_data = {
        "case_id": manifest.case_id,
        "task_id": "AQUIS-002",
        "schema_version": "1.0",
        "generated_at": manifest.generated_at,
        "gate_status": {"gate3": "N/A", "gate4": "N/A"},
        "artifacts": [
            {
                "role": Path(fname).stem,
                "path": f"outputs/aquis002/{fname}",
                "size_bytes": (output_dir / fname).stat().st_size if (output_dir / fname).exists() else 0,
            }
            for fname in manifest.files
        ],
    }
    manifest_path.write_text(json.dumps(manifest_data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[AQUIS-002-DEL] Done. Manifest: {manifest_path}")

    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate AQUIS-002 deliverables for a case.")
    parser.add_argument("--case-id", required=True, help="Case ID (e.g., dp-pet-001)")
    parser.add_argument("--vertical", required=True,
                        help="ICP vertical: ecommerce, ecommerce-pet, ecommerce-moda, b2b-saas")
    parser.add_argument("--client-label", default=None, help="Client display name")
    parser.add_argument("--analyst", default="Conectivo", help="Analyst name")
    parser.add_argument("--utm-coverage", type=float, default=None,
                        help="UTM/channel coverage rate (0.0-1.0)")
    parser.add_argument("--cac-json", default=None,
                        help='CAC per channel as JSON, e.g. \'{"google_search": 85.0, "meta": 120.0}\'')
    parser.add_argument("--strict-pages", action="store_true",
                        help="Raise error if Entregavel 4 exceeds 15 pages")
    args = parser.parse_args()

    cfg = {}
    if args.client_label:
        cfg["client_label"] = args.client_label
    if args.analyst:
        cfg["analyst"] = args.analyst
    if args.utm_coverage is not None:
        cfg["utm_coverage_pct"] = args.utm_coverage
    if args.cac_json:
        try:
            cfg["cac_by_channel"] = json.loads(args.cac_json)
        except json.JSONDecodeError as e:
            print(f"[ERROR] --cac-json is not valid JSON: {e}", file=sys.stderr)
            sys.exit(1)

    result = run(
        case_id=args.case_id,
        vertical=args.vertical,
        engagement_config=cfg or None,
        strict_page_limit=args.strict_pages,
    )

    print("\n=== AQUIS-002 Deliverables Summary ===")
    print(f"Case:         {result.case_id}")
    print(f"Vertical:     {result.vertical}")
    print(f"PII check:    {result.pii_check}")
    print(f"E4 pages:     {result.page_count_e4} (ok={result.page_limit_e4_ok})")
    print(f"Files ({len(result.files)}):")
    for f in result.files:
        print(f"  - {f}")
    sys.exit(0 if result.pii_check != "FAILED" else 1)
