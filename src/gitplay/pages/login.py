from __future__ import annotations

import threading

import flet as ft

from gitplay.api import GitPlayError, login
from gitplay.api.models import DeviceCode
from gitplay.ui import dialogs, octicons
from gitplay.ui.components import is_mounted
from gitplay.ui.theme import (
    BODY,
    BORDER_WIDTH,
    BUTTON,
    FONT_FAMILY,
    META,
    RADIUS,
    SPACE_LG,
    SPACE_MD,
    SPACE_SM,
    SPACE_XL,
    SPACE_XS,
    TITLE,
    Palette,
    scaled,
)

# github.com's sign-in column is 352px wide; everything inside it lines up to
# that width (measured on github.com/login/device at 1280x900).
COLUMN_WIDTH = 352
LOGO_SIZE = 48
PRIMARY_HEIGHT = 40  # --control-large-size, 2.5rem


def build_login_button(palette: Palette, on_click) -> ft.Container:
    """GitHub's primary button: 352x40, green, 14px/500, 6px radius."""
    return ft.Container(
        content=ft.Text(
            "使用 GitHub 登录",
            size=scaled(BUTTON.size),
            weight=ft.FontWeight.W_500,
            color=palette.fg_on_emphasis,
            font_family=FONT_FAMILY,
        ),
        width=COLUMN_WIDTH,
        height=PRIMARY_HEIGHT,
        bgcolor=palette.success_emphasis,
        border=ft.Border.all(BORDER_WIDTH, "#1F232826"),
        border_radius=RADIUS,
        alignment=ft.Alignment.CENTER,
        on_click=lambda e: on_click(),
        ink=True,
    )


def build_sign_in_block(palette: Palette, button: ft.Control) -> ft.Column:
    """The centred column: mark, heading, one line of copy, the primary button.

    The button is passed in rather than built here so the caller can keep a
    handle on the very same control: ``set_enabled`` disables it while a sign-in
    is in flight, and disabling a second instance would do nothing visible.
    """
    return ft.Column(
        [
            octicons.mark_github(palette.fg_default, size=LOGO_SIZE),
            ft.Container(height=SPACE_LG),
            ft.Text(
                "使用 GitHub 登录",
                size=scaled(TITLE.size),
                weight=ft.FontWeight.W_600,
                color=palette.fg_default,
                font_family=FONT_FAMILY,
            ),
            ft.Container(height=SPACE_SM),
            ft.Text(
                "GitPlay 需要读取你的仓库列表，登录在 GitHub 网站上完成。",
                size=scaled(BODY.size),
                weight=ft.FontWeight.W_400,
                color=palette.fg_muted,
                font_family=FONT_FAMILY,
                text_align=ft.TextAlign.CENTER,
                width=COLUMN_WIDTH,
            ),
            ft.Container(height=SPACE_XL),
            button,
        ],
        spacing=0,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        width=COLUMN_WIDTH,
    )


class DeviceDialog:
    """The device-code card, built like a GitHub modal."""

    def __init__(self, palette: Palette, on_cancel) -> None:
        self.code_box = dialogs.code_block("------", palette)
        self.link = ft.TextSpan(
            "",
            style=ft.TextStyle(
                decoration=ft.TextDecoration.UNDERLINE,
                color=palette.fg_link,
                font_family=FONT_FAMILY,
                size=scaled(BODY.size),
            ),
        )
        self.body = ft.Column(
            [
                ft.Text(
                    "浏览器已自动打开 GitHub 授权页面。如果没有弹出，打开下面的地址：",
                    size=scaled(BODY.size),
                    color=palette.fg_default,
                    font_family=FONT_FAMILY,
                ),
                ft.Text(spans=[self.link]),
                ft.Container(height=SPACE_XS),
                ft.Text(
                    "然后输入这个验证码：",
                    size=scaled(BODY.size),
                    color=palette.fg_default,
                    font_family=FONT_FAMILY,
                ),
                self.code_box,
                ft.Row(
                    [
                        ft.ProgressRing(
                            width=16, height=16, stroke_width=2, color=palette.fg_muted
                        ),
                        ft.Text(
                            "等待授权中…",
                            size=scaled(META.size),
                            color=palette.fg_muted,
                            font_family=FONT_FAMILY,
                        ),
                    ],
                    spacing=8,
                    tight=True,
                ),
            ],
            spacing=SPACE_MD,
            tight=True,
        )
        self.dialog = dialogs.dialog(
            palette,
            title="使用 GitHub 登录",
            body=[self.body],
            actions=[
                dialogs.button("取消", palette, on_cancel),
            ],
        )

    def show_code(self, code: DeviceCode) -> None:
        self.code_box.content.value = code.user_code
        self.link.text = code.verification_uri
        self.link.url = code.verification_uri


class SignInScreen:
    """Sign-in button plus the device-code dialog.

    ``on_signed_in`` receives a ready GitPlay client and the user's profile
    once the flow completes. The blocking poll runs on a worker thread; UI
    updates come back through ``page.run_task``.
    """

    def __init__(self, page: ft.Page, on_signed_in, palette: Palette) -> None:
        self.page = page
        self.on_signed_in = on_signed_in
        self.palette = palette
        self.launcher = ft.UrlLauncher()
        # UrlLauncher is a page-level service: until it is attached to the
        # view, launch_url() raises "Control must be added to the page first"
        # and the browser never opens.
        page.services.append(self.launcher)
        self.running = False
        self.button = build_login_button(palette, self.start)
        self.block = build_sign_in_block(palette, self.button)

    def control(self) -> ft.Control:
        """The centred sign-in column.

        Centring is done by the page (``show_login`` sets horizontal and
        vertical alignment to CENTER). Wrapping the column in an expanding
        container does not work: the container reports the column's own height,
        so ``alignment`` has nothing to centre within and the block sits at the
        top of the window.
        """
        return self.block

    def set_enabled(self, enabled: bool) -> None:
        self.button.disabled = not enabled
        self.button.opacity = 1.0 if enabled else 0.6
        # Control.page raises when the control is not mounted, so it cannot be
        # used as a None check; is_mounted walks the parent chain instead.
        if is_mounted(self.button):
            self.button.update()

    def start(self) -> None:
        if self.running:
            return
        self.running = True
        self.set_enabled(False)

        cancelled = threading.Event()
        dialog = DeviceDialog(self.palette, on_cancel=lambda: self.cancel(cancelled))

        async def show_code(code: DeviceCode) -> None:
            if cancelled.is_set():
                return
            dialog.show_code(code)
            self.page.show_dialog(dialog.dialog)
            await self.launcher.launch_url(code.verification_uri)

        def on_code(code: DeviceCode) -> None:
            self.page.run_task(show_code, code)

        def work() -> None:
            try:
                client = login(on_code=on_code, should_stop=cancelled.is_set)
                profile = client.profile()
            except GitPlayError as exc:
                if cancelled.is_set():
                    return
                self.page.run_task(self.fail, str(exc))
                return
            self.page.run_task(self.succeed, client, profile)

        self.page.run_thread(work)

    def cancel(self, cancelled: threading.Event) -> None:
        cancelled.set()
        self.running = False
        self.page.pop_dialog()
        self.set_enabled(True)

    async def fail(self, message: str) -> None:
        self.running = False
        self.page.pop_dialog()
        self.set_enabled(True)
        self.page.show_dialog(ft.SnackBar(ft.Text(f"登录失败：{message}")))

    async def succeed(self, client, profile) -> None:
        self.running = False
        self.page.pop_dialog()
        self.set_enabled(True)
        self.on_signed_in(client, profile)
