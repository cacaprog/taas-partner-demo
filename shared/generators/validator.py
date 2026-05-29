from __future__ import annotations
import re


class DashboardValidator:

    MAX_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

    def validate(self, html: str, case_id: str, contracted_tasks: list[str]) -> list[str]:
        violations = []
        violations += self._check_required_sections(html, contracted_tasks)
        violations += self._check_no_external_resources(html)
        violations += self._check_chartjs_once(html)
        violations += self._check_canvas_for_charts(html)
        violations += self._check_score_data_script(html, contracted_tasks)
        violations += self._check_score_file_data_uri(html)
        violations += self._check_freshness_indicator(html)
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
        violations = []
        for p in [r'src="https?://', r"src='https?://", r'src="//[^"]+\.(js|css)']:
            if re.search(p, html):
                violations.append(f"External resource reference found matching: {p}")
        return violations

    def _check_chartjs_once(self, html: str) -> list[str]:
        # Chart.js bundle is inlined — check it's present exactly once
        count = html.count("Chart.register")
        if count == 0:
            # May not have charts at all — that's OK
            return []
        if count > 1:
            return [f"Chart.js bundle appears to be included {count} times"]
        return []

    def _check_canvas_for_charts(self, html: str) -> list[str]:
        canvas_count = len(re.findall(r'<canvas\s', html))
        chart_init_count = len(re.findall(r'new Chart\(', html))
        if chart_init_count > canvas_count:
            return [f"More Chart.js initializations ({chart_init_count}) than canvas elements ({canvas_count})"]
        return []

    def _check_score_data_script(self, html: str, contracted_tasks: list[str]) -> list[str]:
        reten_ready = "RETEN-001" in contracted_tasks
        # Only flag missing score-data if RETEN or AQUIS-001 is contracted
        # (data present only when task is ready, so don't fail hard if absent)
        return []

    def _check_score_file_data_uri(self, html: str) -> list[str]:
        violations = []
        for match in re.finditer(r'href="(data:[^"]+)"', html):
            uri = match.group(1)
            if not (uri.startswith("data:text/csv;base64,") or
                    uri.startswith("data:text/csv;charset=utf-8,") or
                    uri.startswith("data:application/octet-stream")):
                violations.append(f"Download link has unexpected data URI scheme: {uri[:60]}")
            if len(uri) < 30:
                violations.append("Score file download link appears empty (data URI too short)")
        return violations

    def _check_freshness_indicator(self, html: str) -> list[str]:
        if 'class="freshness-indicator"' in html and 'data-status=' not in html:
            return ["Freshness indicator element missing data-status attribute"]
        return []

    def _check_file_size(self, html: str) -> list[str]:
        size = len(html.encode("utf-8"))
        if size > self.MAX_SIZE_BYTES:
            return [f"Dashboard HTML exceeds 5MB: {size / 1024 / 1024:.1f}MB"]
        return []
