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
    PAGE_PADDING,
    SECTION,
    Palette,
)

HEADER_HEIGHT = 64
NAV_ITEMS = [
    ("概览", "/"),
    ("仓库", "/repositories"),
]


def top_bar(
    profile: UserProfile,
    palette: Palette,
    active: str,
    on_navigate: Callable[[str], None],
    on_logout: Callable[[], None],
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


def shell(
    profile: UserProfile,
    palette: Palette,
    active: str,
    body: ft.Control,
    on_navigate: Callable[[str], None],
    on_logout: Callable[[], None],
) -> ft.Control:
    """Header plus a page container with github.com's 32px gutters."""
    return ft.Container(
        content=ft.Column(
            [
                top_bar(profile, palette, active, on_navigate, on_logout),
                ft.Container(
                    content=body,
                    expand=True,
                    padding=ft.Padding.symmetric(horizontal=PAGE_PADDING, vertical=PAGE_PADDING),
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
