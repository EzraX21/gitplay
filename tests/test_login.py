"""The sign-in screen mirrors github.com/login/device.

Measured there at a 1280x900 viewport:

* content column 352px wide, centred horizontally
* the mark-github logo 48x48 above the form
* heading 20px/600/30
* the primary button 352x40, green #1F883D, 14px/500, 6px radius
"""

from __future__ import annotations

import flet as ft

from gitplay.pages.login import (
    COLUMN_WIDTH,
    LOGO_SIZE,
    PRIMARY_HEIGHT,
    SignInScreen,
    build_login_button,
    build_sign_in_block,
)
from gitplay.ui.theme import DARK, LIGHT, palette_for
from tests.test_pages import walk


class FakePage:
    def __init__(self) -> None:
        self.controls: list[ft.Control] = []
        self.platform_brightness = ft.Brightness.LIGHT

    def run_task(self, handler, *args, **kwargs):  # pragma: no cover - not exercised
        raise AssertionError("unexpected task")

    def run_thread(self, handler, *args, **kwargs):  # pragma: no cover - not exercised
        raise AssertionError("unexpected thread")


def texts(control: ft.Control) -> list[str]:
    return [c.value for c in walk(control) if isinstance(c, ft.Text) and c.value]


def test_column_width_matches_the_site() -> None:
    assert COLUMN_WIDTH == 352
    assert LOGO_SIZE == 48
    assert PRIMARY_HEIGHT == 40


def test_control_is_the_block_itself() -> None:
    """The page does the centring, so the screen hands over the column as-is.

    Wrapping it in an expanding Container does not centre it: the container
    takes the column's height, so ``alignment`` has nothing to work with.
    """
    screen = SignInScreen(FakePage(), on_signed_in=lambda client, profile: None, palette=LIGHT)

    assert screen.control() is screen.block
    assert screen.block.width == COLUMN_WIDTH


def test_block_starts_with_the_github_mark() -> None:
    block = build_sign_in_block(LIGHT, build_login_button(LIGHT, lambda: None))

    first = block.controls[0]
    assert isinstance(first, ft.Image)
    assert first.src == "octicons/mark-github-24.svg"
    assert (first.width, first.height) == (LOGO_SIZE, LOGO_SIZE)


def test_block_has_a_heading_and_one_line_of_copy() -> None:
    block = build_sign_in_block(LIGHT, build_login_button(LIGHT, lambda: None))
    labels = texts(block)

    assert "使用 GitHub 登录" in labels
    assert any("GitPlay" in label for label in labels)


def test_primary_button_is_352_by_40_and_green() -> None:
    button = build_login_button(LIGHT, lambda: None)

    assert button.width == COLUMN_WIDTH
    assert button.height == PRIMARY_HEIGHT
    assert button.bgcolor == LIGHT.success_emphasis == "#1F883D"
    assert button.border_radius == 6


def test_button_label_is_chinese() -> None:
    button = build_login_button(LIGHT, lambda: None)

    assert "使用 GitHub 登录" in texts(button)


def test_button_tints_with_the_palette() -> None:
    dark = build_login_button(DARK, lambda: None)
    light = build_login_button(LIGHT, lambda: None)

    assert dark.bgcolor == DARK.success_emphasis
    assert dark.bgcolor != light.bgcolor


def test_button_click_reaches_the_callback() -> None:
    clicked: list[bool] = []
    button = build_login_button(LIGHT, lambda: clicked.append(True))

    button.on_click(None)

    assert clicked == [True]


def test_login_button_uses_the_primer_font() -> None:
    button = build_login_button(LIGHT, lambda: None)
    label = next(c for c in walk(button) if isinstance(c, ft.Text))

    assert label.font_family == "Mona Sans"


def test_screen_uses_the_palette_it_was_given() -> None:
    dark = SignInScreen(FakePage(), on_signed_in=lambda c, p: None, palette=DARK)

    assert dark.button.bgcolor == DARK.success_emphasis
    assert palette_for(True) is DARK


def test_the_button_it_disables_is_the_one_on_screen() -> None:
    """set_enabled() reads self.button.page, which a second unmounted button lacks."""
    screen = SignInScreen(FakePage(), on_signed_in=lambda c, p: None, palette=LIGHT)

    assert screen.button is screen.block.controls[-1]
