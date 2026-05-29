from __future__ import annotations
from pathlib import Path
import pandas as pd
from ..models import Deliverable
from ..readers.qa_readers import read_gate4_report
from .score_file_encoder import encode_csv
from .import_guide_builder import build as build_import_guide
from .model_card_builder import build as build_model_card

_TASK_DELIVERABLES: dict[str, list[dict]] = {
    "DIAG-001": [
        {"name": "Relatório de Prontidão de Dados", "format": "PDF", "file": "DIAG-001-report.md"},
        {"name": "Data Scorecard", "format": "JSON", "file": "scorecard.json"},
    ],
    "RETEN-001": [
        {"name": "Score File de Churn", "format": "CSV", "file": "churn_scores.csv", "is_score_file": True},
        {"name": "Dashboard de Churn", "format": "HTML", "file": "dashboard_churn.html"},
        {"name": "Win-Back Playbook", "format": "PDF", "file": "win_back_playbook.md"},
    ],
    "AQUIS-001": [
        {"name": "Score File de Leads", "format": "CSV", "file": "lead_scores.csv", "is_score_file": True},
        {"name": "Relatório de Scoring", "format": "PDF", "file": "AQUIS-001-report.md"},
    ],
    "AQUIS-002": [
        {"name": "Ranking de Canais", "format": "CSV", "file": "channel_ranking.csv"},
        {"name": "Dashboard de Cohort", "format": "HTML", "file": "cohort_dashboard.html"},
        {"name": "Memo de Realocação de Budget", "format": "PDF", "file": "budget_reallocation_memo.md"},
    ],
    "EXPAN-001": [
        {"name": "Score File de Segmentação", "format": "CSV", "file": "segments_score_file.csv", "is_score_file": True},
        {"name": "Dashboard de Segmentação", "format": "HTML", "file": "segmentation_dashboard.html"},
        {"name": "Relatório de LTV", "format": "PDF", "file": "EXPAN-001-report.md"},
    ],
}


class DeliverableBuilder:

    def __init__(self, case_id: str):
        self.case_id = case_id
        self._case_id = case_id
        self._outputs_dir = Path(__file__).parents[3] / "cases" / case_id / "outputs"
        self._gate4 = read_gate4_report(case_id) or {}

    def build(self, task_id: str, task_status: str) -> list[Deliverable]:
        specs = _TASK_DELIVERABLES.get(task_id, [])
        result = []
        for spec in specs:
            file_path = self._outputs_dir / spec["file"]
            available = task_status == "ready" and file_path.exists()
            download_type = "none"
            download_payload = None
            filename = None
            import_guide = None
            model_card_summary = None

            if available and spec.get("is_score_file"):
                score_date = self._read_score_date(file_path)
                score_type = spec["file"].replace(".csv", "")
                download_payload, filename = encode_csv(file_path, self._case_id, score_type, score_date)
                download_type = "base64_csv"
                import_guide = build_import_guide(self._case_id, task_id)
                model_card_summary = build_model_card(self._case_id, task_id)

            result.append(Deliverable(
                name=spec["name"],
                format=spec["format"],
                status="available" if available else "pending",
                download_type=download_type,
                download_payload=download_payload,
                filename=filename,
                import_guide=import_guide,
                model_card_summary=model_card_summary,
            ))
        return result

    def _read_score_date(self, csv_path: Path) -> str:
        try:
            df = pd.read_csv(csv_path, nrows=1)
            if "score_date" in df.columns:
                return str(df["score_date"].iloc[0])
        except Exception:
            pass
        from datetime import date
        return date.today().isoformat()
