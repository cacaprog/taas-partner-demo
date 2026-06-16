"""Unit tests for diag001_pii_checker."""

import csv
import json
import tempfile
from pathlib import Path

import pytest

from shared.generators.builders.diag001_pii_checker import check_pii
from shared.generators.builders.diag001_models import PiiCheckReport


def _write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def test_clean_data_passes():
    with tempfile.TemporaryDirectory() as tmp:
        data_dir = Path(tmp)
        _write_csv(data_dir / "orders.csv", [
            {"order_id": "ORD-001", "customer_id": "CUST-A", "gmv": "100.0"},
            {"order_id": "ORD-002", "customer_id": "CUST-B", "gmv": "200.0"},
        ])
        report = check_pii(data_dir, dpa_confirmed=False)
        assert isinstance(report, PiiCheckReport)
        assert report.passed is True
        assert len(report.detections) == 0


def test_cpf_pattern_detected():
    with tempfile.TemporaryDirectory() as tmp:
        data_dir = Path(tmp)
        _write_csv(data_dir / "customers.csv", [
            {"customer_id": "CUST-A", "doc": "123.456.789-00"},
        ])
        report = check_pii(data_dir, dpa_confirmed=False)
        assert report.passed is False
        cpf_detections = [d for d in report.detections if d.pattern_type == "cpf"]
        assert len(cpf_detections) > 0


def test_email_pattern_detected():
    with tempfile.TemporaryDirectory() as tmp:
        data_dir = Path(tmp)
        _write_csv(data_dir / "leads.csv", [
            {"lead_id": "L-001", "contact": "user@example.com"},
        ])
        report = check_pii(data_dir, dpa_confirmed=False)
        assert report.passed is False
        email_detections = [d for d in report.detections if d.pattern_type == "email"]
        assert len(email_detections) > 0


def test_name_column_detected_without_dpa():
    with tempfile.TemporaryDirectory() as tmp:
        data_dir = Path(tmp)
        _write_csv(data_dir / "accounts.csv", [
            {"account_id": "ACC-1", "nome_completo": "Empresa X Ltda"},
        ])
        report = check_pii(data_dir, dpa_confirmed=False)
        assert report.passed is False
        name_detections = [d for d in report.detections if d.pattern_type == "name_column"]
        assert len(name_detections) > 0


def test_dpa_flag_suppresses_name_column_blocking():
    with tempfile.TemporaryDirectory() as tmp:
        data_dir = Path(tmp)
        _write_csv(data_dir / "accounts.csv", [
            {"account_id": "ACC-1", "nome": "Empresa X"},
        ])
        report = check_pii(data_dir, dpa_confirmed=True)
        assert report.passed is True
        assert report.dpa_confirmed is True


def test_dpa_does_not_suppress_cpf_detection():
    with tempfile.TemporaryDirectory() as tmp:
        data_dir = Path(tmp)
        _write_csv(data_dir / "data.csv", [
            {"id": "1", "doc": "987.654.321-00"},
        ])
        report = check_pii(data_dir, dpa_confirmed=True)
        assert report.passed is False


def test_report_written_to_case_qa_dir():
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        data_dir = tmp_path / "data" / "raw"
        data_dir.mkdir(parents=True)
        qa_dir = tmp_path / "cases" / "dp-test-001" / "qa"

        _write_csv(data_dir / "orders.csv", [{"order_id": "1", "amount": "50.0"}])

        import os
        orig = os.getcwd()
        os.chdir(tmp_path)
        try:
            report = check_pii(data_dir, dpa_confirmed=False, case_id="dp-test-001")
        finally:
            os.chdir(orig)

        report_file = tmp_path / "cases" / "dp-test-001" / "qa" / "pii_check_report.json"
        assert report_file.exists()
        data = json.loads(report_file.read_text())
        assert "passed" in data
        assert "detections" in data
