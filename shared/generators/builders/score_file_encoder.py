from __future__ import annotations
import base64
from pathlib import Path


def encode_csv(file_path: Path, case_id: str, score_type: str, score_date: str) -> tuple[str, str]:
    """Return (data_uri, suggested_filename) for the given CSV file."""
    raw = file_path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    data_uri = f"data:text/csv;base64,{b64}"
    filename = f"{score_type}_{case_id}_{score_date}.csv"
    return data_uri, filename
