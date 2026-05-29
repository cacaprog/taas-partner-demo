from __future__ import annotations
import base64
from pathlib import Path

_ASSETS_DIR = Path(__file__).parent.parent / "assets" / "client-dashboard"


def inline_file_as_base64(path: str | Path) -> str:
    return base64.b64encode(Path(path).read_bytes()).decode("ascii")


def inline_js(path: str | Path) -> str:
    return Path(path).read_text(encoding="utf-8")


def get_chartjs_bundle() -> str:
    return inline_js(_ASSETS_DIR / "chartjs.min.js")


def get_css() -> str:
    return inline_js(_ASSETS_DIR / "styles" / "dashboard.css")


def get_font_face_css() -> str:
    fraunces_b64 = inline_file_as_base64(_ASSETS_DIR / "fonts" / "fraunces.woff2")
    dm_sans_b64 = inline_file_as_base64(_ASSETS_DIR / "fonts" / "dm-sans.woff2")
    return (
        "@font-face {"
        " font-family: 'Fraunces';"
        " font-style: normal;"
        " font-weight: 300 400;"
        " font-display: swap;"
        f" src: url('data:font/woff2;base64,{fraunces_b64}') format('woff2');"
        " }\n"
        "@font-face {"
        " font-family: 'DM Sans';"
        " font-style: normal;"
        " font-weight: 300 500;"
        " font-display: swap;"
        f" src: url('data:font/woff2;base64,{dm_sans_b64}') format('woff2');"
        " }"
    )
