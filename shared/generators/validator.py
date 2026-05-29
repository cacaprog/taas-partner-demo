from __future__ import annotations
import re


class DashboardValidator:

    MAX_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

    def validate(self, html: str, case_id: str, contracted_tasks: list[str]) -> list[str]:
        violations = []
        violations += self._check_required_sections(html, contracted_tasks)
        violations += self._check_no_external_resources(html)
        violations += self._check_plotly_once(html)
        violations += self._check_score_file_data_uri(html)
        violations += self._check_file_size(html)
        return violations

    def _check_required_sections(self, html: str, contracted_tasks: list[str]) -> list[str]:
        v = []
        task_id_map = {
            "DIAG-001": "diag-001",
            "RETEN-001": "reten-001",
            "AQUIS-001": "aquis-001",
            "AQUIS-002": "aquis-002",
            "EXPAN-001": "expan-001",
        }
        for task_id in contracted_tasks:
            section_id = task_id_map.get(task_id)
            if section_id and f'id="{section_id}"' not in html:
                v.append(f"Missing required section: <section id=\"{section_id}\">")
        for task_id, section_id in task_id_map.items():
            if task_id not in contracted_tasks and f'id="{section_id}"' in html:
                v.append(f"Non-contracted task section present: {section_id}")
        return v

    def _check_no_external_resources(self, html: str) -> list[str]:
        patterns = [
            r'src="https?://',
            r"src='https?://",
            r'href="https?://',
            r"href='https?://",
            r'src="//[^"]+\.(js|css)',
        ]
        violations = []
        for p in patterns:
            if re.search(p, html):
                violations.append(f"External resource reference found matching: {p}")
        return violations

    def _check_plotly_once(self, html: str) -> list[str]:
        count = html.count("Plotly.newPlot")
        if count == 0:
            return []
        bundle_count = html.count("window.PlotlyConfig")
        if bundle_count > 1:
            return [f"Plotly JS bundle included {bundle_count} times (should be 1)"]
        return []

    def _check_score_file_data_uri(self, html: str) -> list[str]:
        violations = []
        for match in re.finditer(r'href="(data:[^"]+)"', html):
            uri = match.group(1)
            if not uri.startswith("data:text/csv;base64,") and not uri.startswith("data:application/octet-stream"):
                violations.append(f"Download link has unexpected data URI scheme: {uri[:60]}")
            if len(uri) < 50:
                violations.append("Score file download link appears empty (data URI too short)")
        return violations

    def _check_file_size(self, html: str) -> list[str]:
        size = len(html.encode("utf-8"))
        if size > self.MAX_SIZE_BYTES:
            return [f"Dashboard HTML exceeds 5MB: {size / 1024 / 1024:.1f}MB"]
        return []
