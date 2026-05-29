from __future__ import annotations
from typing import TypedDict


class ThemePalette(TypedDict):
    risk_tiers: list[str]       # 4 colors: [critical, high, medium, low]
    channel_series: list[str]   # up to 8 colors for multi-channel charts
    trend_primary: str
    trend_secondary: str
    reference_line: str
    grid_color: str
    tick_color: str
    tooltip_bg: str
    tooltip_text: str


DARK_PALETTE: ThemePalette = ThemePalette(
    risk_tiers=["#e05252", "#e09252", "#d4c45a", "#7db87d"],
    channel_series=["#6b9fd4", "#7db87d", "#c8956a", "#d4a847", "#a07dc8", "#e05252", "#6bd4c8", "#d46b9f"],
    trend_primary="#6b9fd4",
    trend_secondary="#d4a847",
    reference_line="rgba(240,237,232,0.25)",
    grid_color="rgba(255,255,255,0.06)",
    tick_color="rgba(240,237,232,0.45)",
    tooltip_bg="#1a1a1a",
    tooltip_text="#f0ede8",
)

LIGHT_PALETTE: ThemePalette = ThemePalette(
    risk_tiers=["#c0392b", "#c06010", "#8a7a10", "#2d7a2d"],
    channel_series=["#2563a8", "#2d7a2d", "#9a5a30", "#b8860b", "#7040a0", "#c0392b", "#2a9a90", "#a03070"],
    trend_primary="#2563a8",
    trend_secondary="#b8860b",
    reference_line="rgba(26,26,26,0.20)",
    grid_color="rgba(0,0,0,0.07)",
    tick_color="rgba(26,26,26,0.55)",
    tooltip_bg="#ffffff",
    tooltip_text="#1a1a1a",
)
