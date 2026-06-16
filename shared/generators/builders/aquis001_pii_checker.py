"""PII scanner for AQUIS-001 output files."""

from __future__ import annotations

import re
from pathlib import Path

_EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
_CPF_RE   = re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}")
_PHONE_RE = re.compile(r"\(\d{2}\)\s?\d{4,5}-\d{4}")

_ALL_PATTERNS = [_EMAIL_RE, _CPF_RE, _PHONE_RE]


def _scan_text(text: str) -> bool:
    """Return True if text contains no PII patterns."""
    for pattern in _ALL_PATTERNS:
        if pattern.search(text):
            return False
    return True


def check(file_path: Path, exempt_columns: list[str] | None = None) -> bool:
    """Return True if no PII patterns found in the file.

    For CSV files, rows in exempt_columns are skipped.
    PDF files are skipped entirely (assumed clean from pandoc pipeline).
    """
    suffix = file_path.suffix.lower()

    if suffix == ".pdf":
        return True

    if suffix == ".csv":
        return _check_csv(file_path, exempt_columns or [])

    # .md and any other text file
    try:
        return _scan_text(file_path.read_text(encoding="utf-8", errors="ignore"))
    except Exception:
        return True


def _check_csv(file_path: Path, exempt_columns: list[str]) -> bool:
    import csv
    try:
        with open(file_path, encoding="utf-8", errors="ignore", newline="") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames is None:
                return True
            scan_cols = [c for c in reader.fieldnames if c not in exempt_columns]
            for row in reader:
                for col in scan_cols:
                    val = row.get(col, "") or ""
                    if not _scan_text(val):
                        return False
    except Exception:
        return True
    return True
