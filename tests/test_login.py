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
        self.services: list[ft.Control] = []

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


def test_clicking_sign_in_does_not_raise_when_the_button_is_unmounted() -> None:
    """Regression: Control.page raises instead of returning None.

    The desktop run crashed with "Control must be added to the page first"
    because set_enabled() used ``self.button.page is not None`` as its mount
    check. The handler has to survive a tree that was never attached.
    """
    screen = SignInScreen(FakePage(), on_signed_in=lambda c, p: None, palette=LIGHT)

    screen.set_enabled(False)  # must not raise

    assert screen.button.disabled is True


def test_set_enabled_restores_the_button() -> None:
    screen = SignInScreen(FakePage(), on_signed_in=lambda c, p: None, palette=LIGHT)

    screen.set_enabled(False)
    screen.set_enabled(True)

    assert screen.button.disabled is False
    assert screen.button.opacity == 1.0


def test_start_survives_an_unmounted_tree() -> None:
    """start() calls set_enabled() and then run_thread; neither may explode."""
    page = FakePage()
    page.run_thread = lambda handler, *a, **k: None  # swallow the worker
    screen = SignInScreen(page, on_signed_in=lambda c, p: None, palette=LIGHT)

    screen.start()

    assert screen.running is True
    assert screen.button.disabled is True


class RecordingPage(FakePage):
    """A page that records dialogs and runs worker callbacks inline."""

    def __init__(self) -> None:
        super().__init__()
        self.dialogs: list[ft.Control] = []
        self.shown: list[ft.Control] = []  # every dialog ever shown
        self.tasks: list = []

    def run_thread(self, handler, *args, **kwargs) -> None:
        handler(*args, **kwargs)

    def run_task(self, handler, *args, **kwargs) -> None:
        # Flet schedules these on the event loop; run them straight away so the
        # test sees the result of the click.
        import asyncio
        import inspect

        result = handler(*args, **kwargs)
        if inspect.isawaitable(result):
            asyncio.run(result)
        self.tasks.append(result)

    def show_dialog(self, dialog: ft.Control) -> None:
        self.dialogs.append(dialog)
        self.shown.append(dialog)

    def pop_dialog(self) -> None:
        self.dialogs.clear()


def test_clicking_sign_in_shows_the_device_code_dialog(monkeypatch) -> None:
    """The whole handler chain: click -> device code -> dialog -> signed in."""
    from gitplay.api.models import DeviceCode, StoredToken
    from gitplay.pages import login as login_page

    issued = DeviceCode(
        device_code="dev",
        user_code="ABCD-1234",
        verification_uri="https://github.com/login/device",
        expires_at=__import__("datetime").datetime.now(__import__("datetime").UTC)
        + __import__("datetime").timedelta(minutes=15),
        interval=5,
    )

    class FakeClient:
        def profile(self):
            return "profile"

    def fake_login(*, on_code=None, should_stop=None):
        on_code(issued)
        return FakeClient()

    monkeypatch.setattr(login_page, "login", fake_login)
    monkeypatch.setattr(login_page, "StoredToken", StoredToken, raising=False)

    page = RecordingPage()
    signed_in: list[tuple] = []
    screen = SignInScreen(
        page,
        on_signed_in=lambda client, profile: signed_in.append((client, profile)),
        palette=LIGHT,
    )

    opened: list[str] = []

    async def no_browser(url: str) -> None:
        opened.append(url)

    screen.launcher.launch_url = no_browser

    screen.start()

    assert page.shown, "the device-code dialog should be shown"
    assert opened == ["https://github.com/login/device"]
    # signing in succeeded, so the dialog was closed and the callback ran
    assert page.dialogs == []
    assert len(signed_in) == 1
    assert screen.running is False
    # the code made it onto the dialog
    assert "ABCD-1234" in texts(page.shown[0])
