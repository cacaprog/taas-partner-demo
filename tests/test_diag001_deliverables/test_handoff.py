"""Unit tests for diag001_handoff deadline tracking."""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from shared.generators.builders.diag001_handoff import (
    check_deadline,
    record_recording,
    record_session,
)


def test_check_deadline_returns_true_when_past_deadline(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    case_id = "dp-handoff-001"
    past_time = datetime.now(tz=timezone.utc) - timedelta(hours=25)
    record_session(case_id, past_time, decisor_confirmed=True)
    assert check_deadline(case_id) is True


def test_check_deadline_returns_false_when_within_window(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    case_id = "dp-handoff-002"
    future_session = datetime.now(tz=timezone.utc) + timedelta(hours=1)
    record_session(case_id, future_session, decisor_confirmed=True)
    assert check_deadline(case_id) is False


def test_check_deadline_returns_false_when_recording_link_set(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    case_id = "dp-handoff-003"
    past_time = datetime.now(tz=timezone.utc) - timedelta(hours=30)
    record_session(case_id, past_time, decisor_confirmed=True)
    record_recording(case_id, "https://drive.google.com/recording-link")
    assert check_deadline(case_id) is False


def test_record_recording_idempotent(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    case_id = "dp-handoff-004"
    session_time = datetime.now(tz=timezone.utc) + timedelta(hours=2)
    record_session(case_id, session_time, decisor_confirmed=True)
    record_recording(case_id, "https://example.com/rec1")
    record_recording(case_id, "https://example.com/rec1")
    meta = json.loads((tmp_path / "cases" / case_id / "outputs" / "diag001" / "05_handoff_meta.json").read_text())
    assert meta["recording_link"] == "https://example.com/rec1"


def test_handoff_meta_has_correct_recording_deadline(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    case_id = "dp-handoff-005"
    session_time = datetime(2026, 6, 10, 14, 0, 0, tzinfo=timezone.utc)
    record_session(case_id, session_time, decisor_confirmed=False)
    meta_path = tmp_path / "cases" / case_id / "outputs" / "diag001" / "05_handoff_meta.json"
    meta = json.loads(meta_path.read_text())
    deadline = datetime.fromisoformat(meta["recording_deadline"])
    expected = session_time + timedelta(hours=24)
    assert deadline == expected


def test_record_recording_raises_when_no_session(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(FileNotFoundError):
        record_recording("dp-nonexistent", "https://example.com/recording")


def test_check_deadline_returns_false_when_no_meta(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert check_deadline("dp-no-meta") is False
