"""Entregável 5 — Handoff Session Brief builder and tracking."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from .diag001_models import DeliverableManifest, EngagementConfig, HandoffSession
from .diag001_pdf_utils import compile_pdf
from .diag001_vertical_config import VerticalConfig

_TEMPLATES_DIR = Path(__file__).parents[2] / "templates" / "diag001"


def _meta_path(case_id: str) -> Path:
    return Path(f"cases/{case_id}/outputs/diag001/05_handoff_meta.json")


def build_brief(
    case_id: str,
    config: VerticalConfig,
    engagement: EngagementConfig,
    manifest: DeliverableManifest | None = None,
    session: HandoffSession | None = None,
) -> Path:
    """Render and compile the Entregável 5 handoff session brief."""
    out_dir = Path(f"cases/{case_id}/outputs/diag001")
    out_dir.mkdir(parents=True, exist_ok=True)

    env = Environment(loader=FileSystemLoader(str(_TEMPLATES_DIR)), autoescape=False)
    template = env.get_template("05_handoff_brief.md.j2")
    rendered = template.render(engagement=engagement, manifest=manifest, session=session)

    md_path = out_dir / "05_handoff_brief.md"
    md_path.write_text(rendered, encoding="utf-8")

    pdf_path = out_dir / "05_handoff_brief.pdf"
    compile_pdf(md_path, pdf_path)

    return md_path


def record_session(
    case_id: str,
    scheduled_datetime: datetime,
    decisor_confirmed: bool,
) -> Path:
    """Write 05_handoff_meta.json when the session is scheduled."""
    deadline = scheduled_datetime + timedelta(hours=24)
    session_data = {
        "case_id": case_id,
        "scheduled_datetime": scheduled_datetime.isoformat(),
        "decisor_confirmed": decisor_confirmed,
        "recording_deadline": deadline.isoformat(),
        "recording_link": None,
        "recording_overdue": False,
    }
    meta = _meta_path(case_id)
    meta.parent.mkdir(parents=True, exist_ok=True)
    with open(meta, "w", encoding="utf-8") as f:
        json.dump(session_data, f, indent=2, ensure_ascii=False)
    return meta


def record_recording(case_id: str, recording_link: str) -> None:
    """Update 05_handoff_meta.json with the recording link (idempotent)."""
    meta = _meta_path(case_id)
    if not meta.exists():
        raise FileNotFoundError(
            f"No handoff session recorded for '{case_id}'. Call record_session() first."
        )
    with open(meta, encoding="utf-8") as f:
        data = json.load(f)
    data["recording_link"] = recording_link
    data["recording_overdue"] = False
    with open(meta, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def check_deadline(case_id: str) -> bool:
    """Return True if the recording deadline has passed without a recording link."""
    meta = _meta_path(case_id)
    if not meta.exists():
        return False
    with open(meta, encoding="utf-8") as f:
        data = json.load(f)
    if data.get("recording_link"):
        return False
    deadline_str = data.get("recording_deadline")
    if not deadline_str:
        return False
    deadline = datetime.fromisoformat(deadline_str)
    if deadline.tzinfo is None:
        deadline = deadline.replace(tzinfo=timezone.utc)
    now = datetime.now(tz=timezone.utc)
    overdue = now > deadline
    if overdue and not data.get("recording_overdue"):
        data["recording_overdue"] = True
        with open(meta, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    return overdue
