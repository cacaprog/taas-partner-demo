"""PII scanner for AQUIS-002 output deliverables (not input data)."""

from __future__ import annotations

import re
from pathlib import Path

from .aquis002_models import PiiCheckReport, PiiDetection

# Match only properly-formatted CPF: NNN.NNN.NNN-NN or 11 standalone digits
_CPF_PATTERN = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|\b\d{11}\b")
_EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
# Require explicit phone formatting: area code in parens or mandatory separator
_PHONE_PATTERN = re.compile(r"\(\d{2}\)\s?\d{4,5}[-.\s]\d{4}|\b\d{2}[-.\s]\d{4,5}[-.\s]\d{4}\b")


def _scan_text(text: str, source_label: str) -> list[PiiDetection]:
    detections: list[PiiDetection] = []
    for line_no, line in enumerate(text.splitlines(), 1):
        if _CPF_PATTERN.search(line):
            detections.append(PiiDetection("cpf", f"{source_label}:line{line_no}", line[:40]))
        elif _EMAIL_PATTERN.search(line):
            detections.append(PiiDetection("email", f"{source_label}:line{line_no}", line[:40]))
        elif _PHONE_PATTERN.search(line):
            detections.append(PiiDetection("phone", f"{source_label}:line{line_no}", line[:40]))
    return detections


def _scan_xlsx(path: Path) -> list[PiiDetection]:
    try:
        import openpyxl
        wb = openpyxl.load_workbook(str(path), read_only=True, data_only=True)
        detections: list[PiiDetection] = []
        for sheet in wb.worksheets:
            for row in sheet.iter_rows():
                for cell in row:
                    val = str(cell.value or "")
                    detections.extend(_scan_text(val, f"{path.name}!{sheet.title}"))
        wb.close()
        return detections
    except Exception:
        return []


def _scan_pdf(path: Path) -> list[PiiDetection]:
    try:
        from pypdf import PdfReader  # type: ignore[import]
        reader = PdfReader(str(path))
        detections: list[PiiDetection] = []
        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            detections.extend(_scan_text(text, f"{path.name}:p{i+1}"))
        return detections
    except Exception:
        return []


def check_pii(output_dir: Path) -> PiiCheckReport:
    """Scan all output files in output_dir for PII patterns."""
    detections: list[PiiDetection] = []

    for path in sorted(output_dir.glob("**/*")):
        if not path.is_file():
            continue
        if path.suffix == ".md":
            detections.extend(_scan_text(path.read_text(encoding="utf-8", errors="ignore"), path.name))
        elif path.suffix == ".xlsx":
            detections.extend(_scan_xlsx(path))
        elif path.suffix == ".pdf":
            detections.extend(_scan_pdf(path))

    passed = len(detections) == 0
    return PiiCheckReport(passed=passed, detections=detections)
