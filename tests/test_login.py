from __future__ import annotations

import flet as ft

from gitplay.pages.login import SignInScreen, build_login_button
from tests.test_pages import walk


class FakePage:
    def __init__(self) -> None:
        self.controls: list[ft.Control] = []

    def run_task(self, handler, *args, **kwargs):  # pragma: no cover - not exercised
        raise AssertionError("unexpected task")

    def run_thread(self, handler, *args, **kwargs):  # pragma: no cover - not exercised
        raise AssertionError("unexpected thread")


def test_sign_in_screen_fills_the_page_and_centres_the_button() -> None:
    """A bare Column is only as wide as its child, so it cannot centre it.

    Regression: the button used to sit flush against the left edge because the
    root control took the width of the button itself.
    """
    screen = SignInScreen(FakePage(), on_signed_in=lambda client, profile: None)
    control = screen.control()

    assert isinstance(control, ft.Container)
    assert control.expand is True
    assert control.alignment == ft.Alignment.CENTER


def test_sign_in_screen_wraps_the_button_it_exposes() -> None:
    screen = SignInScreen(FakePage(), on_signed_in=lambda client, profile: None)

    assert screen.control().content is screen.button


def test_login_button_says_sign_in_in_chinese() -> None:
    button = build_login_button(lambda e: None)

    labels = [c.value for c in walk(button) if isinstance(c, ft.Text)]
    assert "使用 GitHub 登录" in labels


def test_login_button_is_a_fixed_width_primary_button() -> None:
    button = build_login_button(lambda e: None)

    assert button.width == 280
    assert isinstance(button, ft.FilledButton)
