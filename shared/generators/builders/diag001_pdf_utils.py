"""PDF compilation helper for DIAG-001 deliverables."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

_UNICODE_REPLACEMENTS = [
    ("🟢", "[VIAVEL]"),
    ("🟡", "[CONDICIONAL]"),
    ("🔴", "[INVIAVEL]"),
    ("✅", "[OK]"),
    ("⚠️", "[ATENCAO]"),
    ("⚠",  "[ATENCAO]"),
    ("≥", ">="),
    ("≤", "<="),
    ("≠", "!="),
    ("→", "->"),
    ("↔", "<->"),
    ("←", "<-"),
    ("–", "--"),
    ("—", "---"),
    ("…", "..."),
    ("█", "#"),  # FULL BLOCK █ used in ASCII timeline
    ("▒", "#"),  # MEDIUM SHADE ▒
    ("░", "#"),  # LIGHT SHADE ░
]


def _sanitize_for_latex(text: str) -> str:
    for char, replacement in _UNICODE_REPLACEMENTS:
        text = text.replace(char, replacement)
    return text


def compile_pdf(md_path: Path, pdf_path: Path) -> bool:
    """Compile a Markdown file to PDF via pandoc/pdflatex.

    Sanitizes Unicode characters that pdflatex cannot handle before compiling.
    The original .md file is preserved unchanged.

    Returns True if PDF compiled successfully, False if pandoc is unavailable
    (a [WARN] is printed and the caller can continue with the .md file).
    """
    if not shutil.which("pandoc"):
        print(f"  [WARN] pandoc not found — skipping PDF compilation for {md_path.name}")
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
        print(f"  [WARN] pandoc PDF compilation failed for {md_path.name}: {result.stderr[:200]}")
        return False
    return True
