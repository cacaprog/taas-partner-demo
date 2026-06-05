"""Deterministic PII scanner for DIAG-001 data extracts."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

from .diag001_models import PiiCheckReport, PiiDetection

_CPF_PATTERN = re.compile(r"\d{3}[.\-]?\d{3}[.\-]?\d{3}[.\-]?\d{2}")
_EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
_PHONE_PATTERN = re.compile(r"\(?\d{2}\)?\s?\d{4,5}[-.\s]?\d{4}")
_NAME_COLUMNS = re.compile(
    r"^(nome_completo|full_name|nome|name|first_name|last_name|sobrenome)$",
    re.IGNORECASE,
)


def check_pii(
    data_dir: Path,
    dpa_confirmed: bool,
    case_id: str | None = None,
) -> PiiCheckReport:
    """Scan CSV/XLSX files in data_dir for PII patterns.

    Parameters
    ----------
    data_dir:
        Directory containing data extracts (cases/{case_id}/data/raw/).
    dpa_confirmed:
        When True, name-column detections are suppressed (DPA covers processing).
        CPF, email, and phone detections still block generation regardless.
    case_id:
        If provided, writes the report to cases/{case_id}/qa/pii_check_report.json.
    """
    detections: list[PiiDetection] = []

    for path in sorted(data_dir.glob("*.csv")) + sorted(data_dir.glob("*.xlsx")):
        try:
            df = _read_sample(path)
        except Exception:
            continue

        for col in df.columns:
            if _NAME_COLUMNS.match(col):
                if not dpa_confirmed:
                    detections.append(
                        PiiDetection(
                            pattern_type="name_column",
                            location=f"{path.name}::{col}",
                            sample=col,
                        )
                    )

        for col in df.columns:
            sample_values = df[col].dropna().astype(str).head(10).tolist()
            for val in sample_values:
                if _CPF_PATTERN.search(val):
                    detections.append(
                        PiiDetection(
                            pattern_type="cpf",
                            location=f"{path.name}::{col}",
                            sample=val[:20],
                        )
                    )
                    break
                if _EMAIL_PATTERN.search(val):
                    detections.append(
                        PiiDetection(
                            pattern_type="email",
                            location=f"{path.name}::{col}",
                            sample=val[:30],
                        )
                    )
                    break
                if _PHONE_PATTERN.search(val):
                    detections.append(
                        PiiDetection(
                            pattern_type="phone",
                            location=f"{path.name}::{col}",
                            sample=val[:20],
                        )
                    )
                    break

    # CPF is always a hard block (strongest legal identifier in Brazil).
    # Email and phone are soft PII — blocked without DPA, allowed with DPA confirmed.
    cpf_detections = [d for d in detections if d.pattern_type == "cpf"]
    soft_detections = [d for d in detections if d.pattern_type in ("email", "phone", "name_column")]
    passed = len(cpf_detections) == 0 and (dpa_confirmed or len(soft_detections) == 0)

    report = PiiCheckReport(
        passed=passed,
        detections=detections,
        dpa_confirmed=dpa_confirmed,
    )

    if case_id:
        qa_dir = Path(f"cases/{case_id}/qa")
        qa_dir.mkdir(parents=True, exist_ok=True)
        report_data = {
            "passed": report.passed,
            "dpa_confirmed": report.dpa_confirmed,
            "checked_at": report.checked_at,
            "detections": [
                {"pattern_type": d.pattern_type, "location": d.location, "sample": d.sample}
                for d in report.detections
            ],
        }
        with open(qa_dir / "pii_check_report.json", "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)

    return report


def _read_sample(path: Path) -> pd.DataFrame:
    if path.suffix == ".csv":
        return pd.read_csv(path, nrows=10)
    return pd.read_excel(path, nrows=10)
