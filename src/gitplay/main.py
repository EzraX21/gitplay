"""Entry point for the GitPlay desktop app.

Everything else lives in a subpackage, so this module stays a thin launcher:
build the page, hand off to the app shell, run it.

    python -m gitplay.main
"""

from __future__ import annotations

import flet as ft

from gitplay.app import show_login
from gitplay.ui.theme import palette_for


def main(page: ft.Page) -> None:
    page.title = "GitPlay"
    page.theme_mode = ft.ThemeMode.SYSTEM
    page.padding = 0
    page.bgcolor = palette_for(page.platform_brightness == ft.Brightness.DARK).canvas_default
    show_login(page)


if __name__ == "__main__":
    ft.run(main=main)
