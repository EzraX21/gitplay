"""GitHub's Primer design tokens, transcribed from @primer/primitives.

Values are the light and dark theme colours GitHub itself renders, so the
pages match github.com rather than approximating it.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Palette:
    canvas_default: str
    canvas_subtle: str
    canvas_inset: str
    canvas_emphasis: str
    fg_default: str
    fg_muted: str
    fg_on_emphasis: str
    fg_link: str
    fg_success: str
    fg_attention: str
    fg_danger: str
    accent_emphasis: str
    accent_muted: str
    success_emphasis: str
    success_muted: str
    attention_muted: str
    danger_muted: str
    neutral_emphasis: str
    border_default: str
    border_muted: str


LIGHT = Palette(
    canvas_default="#FFFFFF",
    canvas_subtle="#F6F8FA",
    canvas_inset="#F6F8FA",
    canvas_emphasis="#25292E",
    fg_default="#1F2328",
    fg_muted="#59636E",
    fg_on_emphasis="#FFFFFF",
    fg_link="#0969DA",
    fg_success="#1A7F37",
    fg_attention="#9A6700",
    fg_danger="#D1242F",
    accent_emphasis="#0969DA",
    accent_muted="#DDF4FF",
    success_emphasis="#1F883D",
    success_muted="#DAFBE1",
    attention_muted="#FFF8C5",
    danger_muted="#FFEBE9",
    neutral_emphasis="#59636E",
    border_default="#D1D9E0",
    border_muted="#D1D9E0B3",
)

DARK = Palette(
    canvas_default="#0D1117",
    canvas_subtle="#151B23",
    canvas_inset="#010409",
    canvas_emphasis="#3D444D",
    fg_default="#F0F6FC",
    fg_muted="#9198A1",
    fg_on_emphasis="#FFFFFF",
    fg_link="#4493F8",
    fg_success="#3FB950",
    fg_attention="#D29922",
    fg_danger="#F85149",
    accent_emphasis="#1F6FEB",
    accent_muted="#388BFD1A",
    success_emphasis="#238636",
    success_muted="#2EA04326",
    attention_muted="#BB800926",
    danger_muted="#F851491A",
    neutral_emphasis="#656C76",
    border_default="#3D444D",
    border_muted="#3D444DB3",
)

FONT_STACK = (
    "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, "
    "Arial, sans-serif"
)

MONO_STACK = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

RADIUS = 6
BORDER_WIDTH = 1


def palette_for(is_dark: bool) -> Palette:
    return DARK if is_dark else LIGHT
