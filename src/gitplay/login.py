from __future__ import annotations

import threading

import flet as ft

from gitplay.api import GitPlayError, login
from gitplay.api.models import DeviceCode

GITHUB_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" width="24" height="24">
    <path fill="#FFFFFF" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27s1.36.09 2 .27c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z"/>
</svg>
"""


def build_login_button(on_click) -> ft.FilledButton:
    return ft.FilledButton(
        content=ft.Row(
            controls=[
                ft.Image(src=GITHUB_SVG, width=24, height=24, fit=ft.BoxFit.CONTAIN),
                ft.Text("Sign in with GitHub", color=ft.Colors.WHITE),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
        ),
        width=280,
        style=ft.ButtonStyle(
            bgcolor="#24292e",
            color=ft.Colors.WHITE,
            shape=ft.RoundedRectangleBorder(radius=8),
            padding=ft.Padding.symmetric(horizontal=20, vertical=12),
            overlay_color=ft.Colors.WHITE_10,
            animation_duration=200,
        ),
        on_click=on_click,
    )


class DeviceDialog:
    def __init__(self, on_cancel) -> None:
        self.code = ft.Text("------", size=30, weight=ft.FontWeight.BOLD, selectable=True)
        self.link = ft.TextSpan(
            "",
            style=ft.TextStyle(decoration=ft.TextDecoration.UNDERLINE, color=ft.Colors.BLUE_400),
        )
        self.dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("使用 GitHub 登录"),
            content=ft.Column(
                [
                    ft.Text("浏览器已自动打开授权页面。如果没有弹出，点击下面的地址："),
                    ft.Text(spans=[self.link]),
                    ft.Divider(),
                    ft.Text("然后在页面中输入这个验证码："),
                    self.code,
                    ft.Row(
                        [ft.ProgressRing(width=16, height=16, stroke_width=2), ft.Text("等待授权中…")],
                        spacing=8,
                        tight=True,
                    ),
                ],
                tight=True,
                spacing=12,
            ),
            actions=[ft.TextButton("取消", on_click=on_cancel)],
        )

    def show_code(self, code: DeviceCode) -> None:
        self.code.value = code.user_code
        self.link.text = code.verification_uri
        self.link.url = code.verification_uri


class SignInScreen:
    """Sign-in button plus the device-code dialog.

    ``on_signed_in`` receives a ready GitPlay client and the user's profile
    once the flow completes. The blocking poll runs on a worker thread; UI
    updates come back through ``page.run_task``.
    """

    def __init__(self, page: ft.Page, on_signed_in) -> None:
        self.page = page
        self.on_signed_in = on_signed_in
        self.launcher = ft.UrlLauncher()
        self.running = False
        self.button = build_login_button(lambda e: self.start())

    def control(self) -> ft.Control:
        return ft.Column(
            [self.button],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            expand=True,
        )

    def set_enabled(self, enabled: bool) -> None:
        self.button.disabled = not enabled
        self.button.update()

    def start(self) -> None:
        if self.running:
            return
        self.running = True
        self.set_enabled(False)

        cancelled = threading.Event()
        dialog = DeviceDialog(on_cancel=lambda ev: self.cancel(cancelled))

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


def main(page: ft.Page) -> None:
    page.title = "Git Play"

    def on_signed_in(client, profile) -> None:
        page.show_dialog(ft.SnackBar(ft.Text(f"登录成功：{profile.login}")))

    page.add(SignInScreen(page, on_signed_in).control())


if __name__ == "__main__":
    ft.run(main=main)
