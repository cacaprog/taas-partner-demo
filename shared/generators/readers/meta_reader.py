from __future__ import annotations
import json
from pathlib import Path
from ..models import DataFreshnessMetadata, DataSource
from ..errors import InputValidationError

_CASES_ROOT = Path(__file__).parents[3] / "cases"


def read_dashboard_meta(case_id: str) -> DataFreshnessMetadata:
    path = _CASES_ROOT / case_id / "outputs" / "dashboard_meta.json"
    if not path.exists():
        raise InputValidationError(
            f"dashboard_meta.json not found for {case_id}",
            missing_file=str(path),
        )
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)

    data_freshness = raw.get("data_freshness", {})
    sources: list[DataSource] = []
    if isinstance(data_freshness, dict):
        for name, info in data_freshness.items():
            if isinstance(info, dict):
                sources.append(DataSource(
                    name=name,
                    source=str(info.get("source", "")),
                    date=str(info.get("date", "")),
                    rows=int(info["rows"]) if "rows" in info and info["rows"] is not None else None,
                ))
    elif isinstance(data_freshness, list):
        for item in data_freshness:
            sources.append(DataSource(
                name=str(item.get("name", "")),
                source=str(item.get("source", "")),
                date=str(item.get("date", "")),
                rows=int(item["rows"]) if "rows" in item and item["rows"] is not None else None,
            ))

    return DataFreshnessMetadata(
        last_run=str(raw.get("last_run", "")),
        next_scheduled_run=str(raw.get("next_scheduled_run", "")),
        model_versions=raw.get("model_versions", {}),
        data_sources=sources,
        score_coverage=float(raw.get("score_coverage", 1.0)),
        records_scored=int(raw.get("records_scored", 0)),
        warnings=list(raw.get("warnings", [])),
    )
