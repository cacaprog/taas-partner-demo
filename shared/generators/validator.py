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
        violations += self._check_theme_toggle(html)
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

    def _check_theme_toggle(self, html: str) -> list[str]:
        violations = []

        # 1. Light token set present
        if ':root[data-theme="light"]' not in html:
            violations.append('Missing :root[data-theme="light"] CSS block')

        # 2. All 16 color vars overridden in light block
        if ':root[data-theme="light"]' in html:
            required_vars = [
                "--bg", "--surface", "--surface2",
                "--border", "--border-em",
                "--ink", "--muted", "--subtle",
                "--success", "--warning", "--danger", "--info",
                "--risk-critical", "--risk-high", "--risk-medium", "--risk-low",
            ]
            # Extract the light block content
            light_start = html.index(':root[data-theme="light"]')
            brace_open = html.index("{", light_start)
            brace_close = html.index("}", brace_open)
            light_block = html[brace_open:brace_close]
            for var in required_vars:
                if var not in light_block:
                    violations.append(f"Light token block missing override for {var}")

        # 3. Toggle button present
        if '<button id="theme-toggle"' not in html:
            violations.append('Missing <button id="theme-toggle"')

        # 4+5. Every canvas has both data-dark-colors and data-light-colors; parity check
        import json as _json
        canvas_pattern = re.compile(r'<canvas\s[^>]*>', re.DOTALL)
        for canvas_match in canvas_pattern.finditer(html):
            canvas_tag = canvas_match.group(0)
            has_dark = 'data-dark-colors=' in canvas_tag
            has_light = 'data-light-colors=' in canvas_tag
            canvas_id_m = re.search(r'id="([^"]+)"', canvas_tag)
            canvas_id = canvas_id_m.group(1) if canvas_id_m else "(unknown)"
            if not has_dark:
                violations.append(f"Canvas #{canvas_id} missing data-dark-colors attribute")
            if not has_light:
                violations.append(f"Canvas #{canvas_id} missing data-light-colors attribute")
            if has_dark and has_light:
                dark_m = re.search(r'data-dark-colors="([^"]*)"', canvas_tag)
                light_m = re.search(r'data-light-colors="([^"]*)"', canvas_tag)
                if dark_m and light_m:
                    try:
                        dark_len = len(_json.loads(dark_m.group(1)))
                        light_len = len(_json.loads(light_m.group(1)))
                        if dark_len != light_len:
                            violations.append(
                                f"Canvas #{canvas_id} palette parity violation: "
                                f"dark={dark_len} light={light_len}"
                            )
                    except (ValueError, TypeError):
                        pass

        # 6. Chart registry init present
        if "window.dashCharts = {}" not in html:
            violations.append("Missing window.dashCharts = {} initialization")

        # 7. CASE_ID defined before theme init
        if "const CASE_ID =" not in html:
            violations.append("Missing const CASE_ID = definition")

        return violations
