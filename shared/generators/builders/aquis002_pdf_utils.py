"""PDF compilation and page-count helpers for AQUIS-002 deliverables."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

_UNICODE_REPLACEMENTS = [
    ("≥", ">="),
    ("≤", "<="),
    ("→", "->"),
    ("—", "---"),
    ("–", "--"),
    ("…", "..."),
    ("×", "x"),
    ("°", " graus"),
    (" ", " "),
    ("’", "'"),
    ("“", '"'),
    ("”", '"'),
]


def _sanitize_for_latex(text: str) -> str:
    for char, replacement in _UNICODE_REPLACEMENTS:
        text = text.replace(char, replacement)
    return text


def compile_pdf(md_path: Path, pdf_path: Path) -> bool:
    """Compile a Markdown file to PDF via pandoc.

    Returns True if successful, False with a warning if pandoc is unavailable.
    The original .md file is preserved unchanged.
    """
    if not shutil.which("pandoc"):
        print(f"  [WARN] pandoc not found -- skipping PDF for {md_path.name}")
        return False

    sanitized = _sanitize_for_latex(md_path.read_text(encoding="utf-8"))

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".md", delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write(sanitized)
        tmp_path = Path(tmp.name)

    try:
        result = subprocess.run(
            ["pandoc", str(tmp_path), "-o", str(pdf_path), "--pdf-engine=pdflatex"],
            capture_output=True,
            text=True,
        )
    finally:
        tmp_path.unlink(missing_ok=True)

    if result.returncode != 0:
        print(f"  [WARN] pandoc failed for {md_path.name}: {result.stderr[:200]}")
        return False
    return True


def count_pages(pdf_path: Path) -> int | None:
    """Return number of pages in a PDF, or None if pypdf is unavailable."""
    try:
        from pypdf import PdfReader  # type: ignore[import]
        return len(PdfReader(str(pdf_path)).pages)
    except Exception:
        return None
