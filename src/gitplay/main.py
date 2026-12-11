"""Entry point for the GitPlay desktop app.

Everything else lives in a subpackage, so this module stays a thin launcher:
build the page, hand off to the app shell, run it.

    python -m gitplay.main
"""

from __future__ import annotations

from pathlib import Path

import flet as ft

from gitplay.app import show_login
from gitplay.ui.theme import FONT_ASSET, FONT_FAMILY, palette_for

ASSETS_DIR = Path(__file__).resolve().parent / "assets"


def main(page: ft.Page) -> None:
    page.title = "GitPlay"
    page.theme_mode = ft.ThemeMode.SYSTEM
    page.padding = 0
    # Mona Sans is GitHub's typeface. Registering it and making it the theme
    # default means every control inherits it, including buttons and dialogs
    # that are not built through the text helper.
    page.fonts = {FONT_FAMILY: FONT_ASSET}
    page.theme = ft.Theme(font_family=FONT_FAMILY)
    page.bgcolor = palette_for(page.platform_brightness == ft.Brightness.DARK).canvas_default
    show_login(page)


def run() -> None:
    ft.run(main=main, assets_dir=str(ASSETS_DIR))


if __name__ == "__main__":
    run()
