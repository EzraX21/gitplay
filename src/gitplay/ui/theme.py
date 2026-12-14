"""GitHub's Primer design tokens, transcribed from @primer/primitives.

Every number here was read off github.com with getComputedStyle rather than
guessed, so the app lays out the way the site does. The measurements and the
pages they came from are recorded in ``tests/test_github_parity.py``.
"""

from __future__ import annotations

from dataclasses import dataclass

# Flet writes eight-digit colours as #AARRGGBB, the reverse of CSS. Primer's
# rgba(209,217,224,.7) is therefore "#B3D1D9E0" here, not "#D1D9E0B3": written
# the CSS way it renders as a yellow-green line, which is easy to miss.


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
    counter_bg: str
    control_bg: str
    control_border: str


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
    border_muted="#B3D1D9E0",
    counter_bg="#1F818B98",
    control_bg="#F6F8FA",
    control_border="#D1D9E0",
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
    accent_muted="#1A388BFD",
    success_emphasis="#238636",
    success_muted="#262EA043",
    attention_muted="#26BB8009",
    danger_muted="#1AF85149",
    neutral_emphasis="#656C76",
    border_default="#3D444D",
    border_muted="#B33D444D",
    counter_bg="#33656C76",
    control_bg="#151B23",
    control_border="#3D444D",
)

# Primer's --fontStack-sansSerif, verbatim: Mona Sans first, then the system
# stack. Mona Sans is OFL-1.1 and vendored under assets/fonts.
FONT_FAMILY = "Mona Sans"
FONT_ASSET = "fonts/Mona-Sans.ttf"
FONT_STACK = (
    "Mona Sans, -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', "
    "Helvetica, Arial, sans-serif"
)

MONO_STACK = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

RADIUS = 6
BORDER_WIDTH = 1


@dataclass(frozen=True)
class Type:
    """One rung of github.com's type scale."""

    size: int
    weight: int
    line_height: int


# Measured on github.com at a 1280px viewport.
BODY = Type(14, 400, 21)
DESCRIPTION = Type(14, 400, 21)
NAME = Type(20, 600, 30)
TITLE = Type(20, 600, 30)
META = Type(12, 400, 18)
SECTION = Type(16, 600, 24)
DISPLAY_NAME = Type(24, 600, 30)
NICKNAME = Type(20, 300, 24)
BIO = Type(16, 400, 24)
BUTTON = Type(14, 500, 20)
COUNTER = Type(12, 500, 18)

# Spacing ramp and control geometry.
SPACE_XS = 4
SPACE_SM = 8
SPACE_MD = 12
SPACE_LG = 16
SPACE_XL = 24
SPACE_2XL = 32

CONTROL_HEIGHT = 32
COUNTER_RADIUS = 24
PAGE_PADDING = 32
SIDEBAR_WIDTH = 296
SIDEBAR_GAP = 24
ROW_PADDING_Y = 24
AVATAR_LARGE = 296


def palette_for(is_dark: bool) -> Palette:
    return DARK if is_dark else LIGHT


# --- responsive type scale ----------------------------------------------------
#
# github.com keeps its type fixed and only reflows. This app scales it a little
# with the window, which is a deliberate departure: the reference width (1280)
# reproduces the site exactly, and the scale stays inside ±12.5% so nothing
# drifts far from the measured sizes.

REFERENCE_WIDTH = 1280
MIN_FONT_SCALE = 0.875
MAX_FONT_SCALE = 1.125

_font_scale = 1.0


def font_scale_for(window_width: int | None) -> float:
    """How much to multiply every type size by at this window width."""
    if not window_width or window_width <= 0:
        return 1.0
    raw = window_width / REFERENCE_WIDTH
    return round(min(max(raw, MIN_FONT_SCALE), MAX_FONT_SCALE), 4)


def set_font_scale(scale: float) -> None:
    global _font_scale
    _font_scale = scale


def current_font_scale() -> float:
    return _font_scale


def scaled(size: int) -> int:
    """A type size with the current window scale applied, in whole pixels."""
    return max(9, round(size * _font_scale))
