"""The app ships GitHub's own assets: Primer colours, Octicons, Mona Sans.

Values here come from the published packages, not from eyeballing a screenshot:

* ``@primer/primitives`` 11.10.1 — ``dist/docs/functional/themes/{light,dark}.json``
* ``@primer/octicons`` 19.43.0 — ``build/svg/*-16.svg``
* ``mona-sans`` 1.0.0 — the variable font, OFL-1.1
"""

from __future__ import annotations

import flet as ft
import pytest

import gitplay.main as entry
from gitplay.ui import octicons
from gitplay.ui.components import text
from gitplay.ui.octicons import octicon
from gitplay.ui.theme import (
    BODY,
    DARK,
    FONT_ASSET,
    FONT_FAMILY,
    LIGHT,
)


class FakePage:
    """Just enough of ft.Page for the entry point to configure it."""

    def __init__(self) -> None:
        self.title = ""
        self.theme_mode = None
        self.padding = None
        self.bgcolor = None
        self.fonts: dict[str, str] = {}
        self.theme = None
        self.controls: list[ft.Control] = []
        self.platform_brightness = ft.Brightness.LIGHT
        self.on_platform_brightness_change = None
        self.services: list[ft.Control] = []

    def add(self, *controls: ft.Control) -> None:
        self.controls.extend(controls)

    def update(self) -> None:
        pass


# --- colours -----------------------------------------------------------------


def test_light_palette_matches_primer_tokens() -> None:
    assert LIGHT.canvas_default == "#FFFFFF"  # bgColor-default
    assert LIGHT.canvas_subtle == "#F6F8FA"  # bgColor-muted
    assert LIGHT.canvas_emphasis == "#25292E"  # bgColor-emphasis
    assert LIGHT.fg_default == "#1F2328"  # fgColor-default
    assert LIGHT.fg_muted == "#59636E"  # fgColor-muted
    assert LIGHT.fg_link == "#0969DA"  # fgColor-accent
    assert LIGHT.fg_danger == "#D1242F"  # fgColor-danger
    assert LIGHT.border_default == "#D1D9E0"  # borderColor-default


def test_dark_palette_matches_primer_tokens() -> None:
    assert DARK.canvas_default == "#0D1117"  # bgColor-default, dark
    assert DARK.canvas_subtle == "#151B23"  # bgColor-muted, dark
    assert DARK.fg_default == "#F0F6FC"  # fgColor-default, dark
    assert DARK.fg_muted == "#9198A1"  # fgColor-muted, dark
    assert DARK.fg_link == "#4493F8"  # fgColor-accent, dark


def test_eight_digit_colours_are_alpha_first() -> None:
    """Flet reads #AARRGGBB. Written the CSS way round these paint wrongly.

    rgba(209,217,224,.7) is #B3D1D9E0 here; #D1D9E0B3 would be read as
    alpha=0xD1 with a yellow-green tint.
    """
    assert LIGHT.border_muted == "#B3D1D9E0"
    assert DARK.border_muted == "#B33D444D"
    assert LIGHT.counter_bg == "#1F818B98"


# --- Octicons ----------------------------------------------------------------


def test_octicon_points_at_the_vendored_svg() -> None:
    icon = octicon(octicons.STAR, "#59636E")

    assert isinstance(icon, ft.Image)
    assert icon.src == "octicons/star-16.svg"
    assert icon.color == "#59636E"
    assert (icon.width, icon.height) == (16, 16)


def test_octicon_can_be_scaled() -> None:
    icon = octicon(octicons.REPO, "#59636E", size=24)

    assert (icon.width, icon.height) == (24, 24)


def test_unknown_octicon_fails_loudly() -> None:
    with pytest.raises(FileNotFoundError):
        octicon("no-such-icon", "#000000")


def test_every_named_octicon_exists() -> None:
    for name in (
        octicons.REPO,
        octicons.STAR,
        octicons.FORK,
        octicons.ISSUE,
        octicons.ALERT,
        octicons.PLUS,
        octicons.PEOPLE,
        octicons.CODE,
        octicons.BOOK,
        octicons.CLOCK,
        octicons.SEARCH,
    ):
        assert name in octicons.available(), name


# --- Mona Sans ---------------------------------------------------------------


def test_text_uses_the_primer_font_family() -> None:
    label = text("仓库", LIGHT, BODY)

    assert label.font_family == FONT_FAMILY


def test_font_asset_is_vendored_with_its_licence() -> None:
    assert (octicons.ASSETS / FONT_ASSET).is_file()
    assert (octicons.ASSETS / "fonts" / "MonaSans-LICENSE.txt").is_file()


def test_entry_point_registers_the_font_and_makes_it_the_default() -> None:
    page = FakePage()

    entry.main(page)

    assert page.fonts == {FONT_FAMILY: FONT_ASSET}
    assert page.theme is not None
    assert page.theme.font_family == FONT_FAMILY


def test_entry_point_serves_the_assets_directory() -> None:
    assert entry.ASSETS_DIR.name == "assets"
    assert (entry.ASSETS_DIR / "octicons").is_dir()
    assert (entry.ASSETS_DIR / FONT_ASSET).is_file()
