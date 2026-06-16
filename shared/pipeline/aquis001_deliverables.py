"""AQUIS-001 deliverables pipeline -- generates all 4 formal deliverables."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path


def _get_case_root(case_id: str) -> Path:
    here = Path(__file__).resolve().parents[2]
    return here / "cases" / case_id


def run(
    case_id: str,
    icp: str,
    client_label: str = "Cliente",
    analyst: str = "Conectivo",
    engagement_date: str | None = None,
) -> dict:
    """Run the full AQUIS-001 deliverables pipeline for a given case."""
    from shared.generators.builders.aquis001_models import (
        DeliverableManifest,
        EngagementConfig,
        ManifestEntry,
        MissingInputDataError,
    )
    from shared.generators.builders.aquis001_vertical_config import get_config
    from shared.generators.builders import (
        aquis001_score_enricher as score_enricher,
        aquis001_feature_analysis as feature_analysis,
        aquis001_integration_doc as integration_doc,
        aquis001_executive_report as executive_report,
        aquis001_pii_checker as pii_checker,
    )
    from shared.generators.builders.aquis002_pdf_utils import count_pages

    if engagement_date is None:
        engagement_date = date.today().isoformat()

    case_root = _get_case_root(case_id)

    # ── Pre-flight checks ─────────────────────────────────────────────────────
    required = {
        "lead_scores.csv":          case_root / "outputs" / "lead_scores.csv",
        "aquis001_shap.parquet":    case_root / "data" / "processed" / "aquis001_shap.parquet",
        "aquis001_metrics.json":    case_root / "qa" / "aquis001_metrics.json",
    }
    for name, path in required.items():
        if not path.exists():
            raise MissingInputDataError(
                f"Required input not found: {path}\n"
                f"Run 'uv run python -m shared.pipeline.aquis001 {case_id}' first."
            )

    config = EngagementConfig(
        case_id=case_id,
        icp=icp,
        analyst=analyst,
        client_label=client_label,
        engagement_date=engagement_date,
    )
    vconfig = get_config(icp)
    output_dir = case_root / "outputs" / "aquis001"
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"[AQUIS-001] Generating deliverables for {case_id} / ICP: {icp}")

    # ── Build deliverables ────────────────────────────────────────────────────
    p01 = score_enricher.build(config, vconfig, case_root, output_dir)
    p02_md, p02_pdf = feature_analysis.build(config, vconfig, case_root, output_dir)
    p03_md, p03_pdf = integration_doc.build(config, vconfig, output_dir)
    p04_md, p04_pdf, gate_pass = executive_report.build(config, vconfig, case_root, output_dir)

    # ── PII checks ────────────────────────────────────────────────────────────
    pii_exempt = ["contact_name", "company_name", "contact_title"]
    files_to_check = [
        (p01,    pii_exempt),
        (p02_md, None),
        (p03_md, None),
        (p04_md, None),
    ]
    pii_results: dict[Path, bool] = {}
    for fpath, exempt in files_to_check:
        if fpath and fpath.exists():
            result = pii_checker.check(fpath, exempt_columns=exempt)
            pii_results[fpath] = result
            if not result:
                print(f"  [WARN] PII detected in {fpath.name} -- review before client delivery")

    # ── Build manifest ────────────────────────────────────────────────────────
    manifest = DeliverableManifest(case_id=case_id, icp=icp)

    def _entry(path: Path | None, gate: bool | None = None) -> ManifestEntry | None:
        if path is None or not path.exists():
            return None
        pages = count_pages(path) if path.suffix == ".pdf" else None
        return ManifestEntry(
            path=str(path.relative_to(case_root.parent.parent)),
            size_bytes=path.stat().st_size,
            pii_clean=pii_results.get(path, True),
            page_count=pages,
            gate_pass=gate,
        )

    for entry in [
        _entry(p01),
        _entry(p02_md),
        _entry(p02_pdf),
        _entry(p03_md),
        _entry(p03_pdf),
        _entry(p04_md, gate_pass),
        _entry(p04_pdf, gate_pass),
    ]:
        if entry:
            manifest.entries.append(entry)

    manifest_path = output_dir / "manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "case_id": manifest.case_id,
                "task_id": "AQUIS-001",
                "schema_version": "1.0",
                "generated_at": manifest.generated_at,
                "gate_status": {"gate3": "N/A", "gate4": "N/A"},
                "artifacts": [
                    {
                        "role": Path(e.path).stem,
                        "path": str(Path(e.path).relative_to(Path("cases") / case_id)),
                        "size_bytes": e.size_bytes,
                    }
                    for e in manifest.entries
                ],
            },
            f,
            indent=2,
        )

    # ── Summary ───────────────────────────────────────────────────────────────
    print(f"\n[AQUIS-001] Deliverables complete: {output_dir}")
    print(f"{'File':<45} {'Size':>8}  {'PII':>5}  {'Pages':>6}  Gate")
    print("-" * 75)
    for e in manifest.entries:
        name = Path(e.path).name
        pii = "OK" if e.pii_clean else "WARN"
        pages = str(e.page_count) if e.page_count is not None else "-"
        gate = ("PASS" if e.gate_pass else "FAIL") if e.gate_pass is not None else "-"
        print(f"{name:<45} {e.size_bytes:>8}  {pii:>5}  {pages:>6}  {gate}")

    return {
        "status": "COMPLETED",
        "case_id": case_id,
        "icp": icp,
        "output_dir": str(output_dir),
        "gate_pass": gate_pass,
        "manifest": str(manifest_path),
        "n_entries": len(manifest.entries),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="AQUIS-001 formal deliverables pipeline"
    )
    parser.add_argument("--case", required=True, help="Case ID (e.g. dp-saas-001)")
    parser.add_argument("--icp", required=True, choices=["saas", "ecommerce"],
                        help="ICP variant")
    parser.add_argument("--client", default="Cliente", help="Client label for reports")
    parser.add_argument("--analyst", default="Conectivo", help="Analyst name for reports")
    parser.add_argument("--date", default=None, help="Engagement date (YYYY-MM-DD)")

    args = parser.parse_args()

    try:
        result = run(
            case_id=args.case,
            icp=args.icp,
            client_label=args.client,
            analyst=args.analyst,
            engagement_date=args.date,
        )
        sys.exit(0)
    except Exception as e:
        from shared.generators.builders.aquis001_models import MissingInputDataError
        if isinstance(e, MissingInputDataError):
            print(f"[ERROR] {e}", file=sys.stderr)
            sys.exit(1)
        raise


if __name__ == "__main__":
    main()
