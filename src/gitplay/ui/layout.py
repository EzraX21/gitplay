from __future__ import annotations

from collections.abc import Callable

import flet as ft

from gitplay.api.entities import UserProfile
from gitplay.ui import octicons
from gitplay.ui.octicons import octicon
from gitplay.ui.theme import (
    BODY,
    BORDER_WIDTH,
    BUTTON,
    CONTROL_HEIGHT,
    FONT_FAMILY,
    PAGE_PADDING,
    RADIUS,
    SECTION,
    Palette,
    scaled,
)

HEADER_HEIGHT = 64
# github.com's container-xl: the content column never grows past this, and is
# centred while the header still spans the whole window.
CONTENT_MAX_WIDTH = 1280
NAV_ITEMS = [
    ("概览", "/"),
    ("仓库", "/repositories"),
]


def search_box(
    palette: Palette,
    on_submit: Callable[[str], None],
    *,
    value: str = "",
    width: int = 280,
) -> ft.TextField:
    """The header search field, styled for the dark bar.

    Submitting (Enter) is what triggers the search: filtering on every
    keystroke would rebuild the page and drop focus, the same trap the
    repository list hit.
    """
    return ft.TextField(
        value=value,
        hint_text="搜索仓库…",
        width=width,
        height=CONTROL_HEIGHT,
        text_size=scaled(BODY.size),
        text_style=ft.TextStyle(font_family=FONT_FAMILY, color=palette.fg_on_emphasis),
        hint_style=ft.TextStyle(font_family=FONT_FAMILY, color="#B3FFFFFF", size=scaled(BODY.size)),
        content_padding=ft.Padding.symmetric(horizontal=12, vertical=5),
        bgcolor="#1F2A37",
        border_color="#3D444D",
        focused_border_color=palette.fg_on_emphasis,
        border_radius=RADIUS,
        filled=True,
        fill_color="#1F2A37",
        prefix_icon=ft.Icons.SEARCH,
        on_submit=lambda e: on_submit(e.control.value),
    )


def top_bar(
    profile: UserProfile,
    palette: Palette,
    active: str,
    on_navigate: Callable[[str], None],
    on_logout: Callable[[], None],
    *,
    on_search: Callable[[str], None] | None = None,
    search_value: str = "",
) -> ft.Container:
    """GitHub's global header: 64px tall, dark, white 14px/600 links."""

    def nav_item(label: str, route: str) -> ft.Container:
        is_active = route == active
        return ft.Container(
            content=ft.Text(
                label,
                size=BODY.size,
                weight=ft.FontWeight.W_600 if is_active else ft.FontWeight.W_400,
                color=palette.fg_on_emphasis if is_active else "#B3FFFFFF",
            ),
            padding=ft.Padding.symmetric(horizontal=8, vertical=6),
            on_click=lambda e: on_navigate(route),
            border_radius=6,
        )

    return ft.Container(
        content=ft.Row(
            [
                ft.Row(
                    [
                        octicon(octicons.CODE, palette.fg_on_emphasis, size=20),
                        ft.Text(
                            "GitPlay",
                            size=16,
                            weight=ft.FontWeight.W_600,
                            color=palette.fg_on_emphasis,
                        ),
                        ft.Container(width=16),
                        *[nav_item(label, route) for label, route in NAV_ITEMS],
                    ],
                    spacing=8,
                    tight=True,
                ),
                ft.Container(expand=True),
                *([search_box(palette, on_search, value=search_value)] if on_search else []),
                ft.Row(
                    [
                        ft.CircleAvatar(
                            foreground_image_src=profile.avatar_url,
                            radius=10,
                            content=ft.Text(profile.login[:1].upper(), size=10),
                        ),
                        ft.Text(profile.login, size=BODY.size, color=palette.fg_on_emphasis),
                        ft.Container(
                            content=ft.Text(
                                "退出登录",
                                size=BUTTON.size,
                                weight=ft.FontWeight.W_500,
                                color="#B3FFFFFF",
                            ),
                            padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                            border_radius=6,
                            on_click=lambda e: on_logout(),
                            ink=True,
                        ),
                    ],
                    spacing=8,
                    tight=True,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        height=HEADER_HEIGHT,
        padding=ft.Padding.symmetric(horizontal=PAGE_PADDING, vertical=0),
        bgcolor=palette.canvas_emphasis,
    )


def content_width(window_width: int | None) -> int:
    """The width github.com gives its content column at this window size."""
    if window_width is None:
        return CONTENT_MAX_WIDTH
    return min(window_width, CONTENT_MAX_WIDTH)


def shell(
    profile: UserProfile,
    palette: Palette,
    active: str,
    body: ft.Control,
    on_navigate: Callable[[str], None],
    on_logout: Callable[[], None],
    *,
    window_width: int | None = None,
    on_search: Callable[[str], None] | None = None,
    search_value: str = "",
) -> ft.Control:
    """Full-width header plus a centred, max-1280 content column.

    On github.com the dark header runs edge to edge while the content stops
    growing at 1280px and centres; the two expanding spacers below reproduce
    that without a max-width property, which Flet's Container lacks.
    """
    # Fixed width, no expand: the two spacers beside it take what is left, so
    # the column stays exactly container-xl wide and centred at any window size.
    column = ft.Container(
        content=body,
        width=content_width(window_width),
        padding=ft.Padding.symmetric(horizontal=PAGE_PADDING, vertical=PAGE_PADDING),
    )
    return ft.Container(
        content=ft.Column(
            [
                top_bar(
                    profile,
                    palette,
                    active,
                    on_navigate,
                    on_logout,
                    on_search=on_search,
                    search_value=search_value,
                ),
                ft.Row(
                    [
                        ft.Container(expand=True),
                        column,
                        ft.Container(expand=True),
                    ],
                    spacing=0,
                    expand=True,
                    vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
            ],
            spacing=0,
            expand=True,
        ),
        bgcolor=palette.canvas_default,
        expand=True,
    )


def section_title(title: str, palette: Palette, trailing: ft.Control | None = None) -> ft.Container:
    """A 16px/600 section heading with a rule underneath, as on github.com."""
    row: list[ft.Control] = [
        ft.Text(title, size=SECTION.size, weight=ft.FontWeight.W_600, color=palette.fg_default)
    ]
    if trailing is not None:
        row.append(trailing)
    return ft.Container(
        content=ft.Row(row, spacing=8, tight=True),
        padding=ft.Padding.only(bottom=8),
        border=ft.Border.only(bottom=ft.BorderSide(BORDER_WIDTH, palette.border_default)),
    )
