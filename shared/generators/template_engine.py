from __future__ import annotations
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape

_TEMPLATES_DIR = Path(__file__).parent.parent / "templates" / "client-dashboard"
_REPORT_TEMPLATES_DIR = Path(__file__).parent.parent / "templates" / "output-report"

_env: Environment | None = None
_report_env: Environment | None = None


def _get_env() -> Environment:
    global _env
    if _env is None:
        from .asset_inliner import get_chartjs_bundle, get_css, get_font_face_css
        _env = Environment(
            loader=FileSystemLoader(str(_TEMPLATES_DIR)),
            autoescape=select_autoescape(["html"]),
            trim_blocks=True,
            lstrip_blocks=True,
        )
        _env.globals["chartjs_bundle"] = get_chartjs_bundle()
        _env.globals["css"] = get_css()
        _env.globals["font_face_css"] = get_font_face_css()
    return _env


def get_template(name: str):
    return _get_env().get_template(name)


def _get_report_env() -> Environment:
    global _report_env
    if _report_env is None:
        from .asset_inliner import get_font_face_css
        report_css_path = _REPORT_TEMPLATES_DIR / "styles" / "report.css"
        report_css_content = report_css_path.read_text(encoding="utf-8")
        _report_env = Environment(
            loader=FileSystemLoader(str(_REPORT_TEMPLATES_DIR)),
            autoescape=select_autoescape(["html"]),
            trim_blocks=True,
            lstrip_blocks=True,
        )
        _report_env.globals["css"] = report_css_content
        _report_env.globals["font_face_css"] = get_font_face_css()
    return _report_env


def get_report_template(name: str):
    return _get_report_env().get_template(name)
