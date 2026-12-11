from __future__ import annotations

from collections.abc import Callable

import flet as ft

from gitplay.api.entities import UserProfile
from gitplay.ui.theme import BORDER_WIDTH, Palette

NavItem = tuple[str, str, str]


def top_bar(
    profile: UserProfile,
    palette: Palette,
    active: str,
    on_navigate: Callable[[str], None],
    on_logout: Callable[[], None],
) -> ft.Container:
    def nav_item(label: str, route: str) -> ft.Container:
        is_active = route == active
        return ft.Container(
            content=ft.Row(
                [
                    ft.Icon(
                        ft.Icons.CIRCLE,
                        size=8,
                        color=palette.fg_default if is_active else palette.border_default,
                    ),
                    ft.Text(
                        label,
                        size=14,
                        color=palette.fg_default if is_active else palette.fg_muted,
                        weight=ft.FontWeight.W_600 if is_active else ft.FontWeight.W_400,
                    ),
                ],
                spacing=6,
                tight=True,
            ),
            padding=ft.Padding.symmetric(horizontal=8, vertical=6),
            on_click=lambda e: on_navigate(route),
            ink=True,
            border_radius=6,
        )

    return ft.Container(
        content=ft.Row(
            [
                ft.Row(
                    [
                        ft.Icon(ft.Icons.CODE, size=22, color=palette.fg_default),
                        ft.Text(
                            "GitPlay",
                            size=16,
                            weight=ft.FontWeight.W_600,
                            color=palette.fg_default,
                        ),
                        ft.Container(width=16),
                        nav_item("Dashboard", "/"),
                        nav_item("Repositories", "/repositories"),
                    ],
                    spacing=8,
                    tight=True,
                ),
                ft.Container(expand=True),
                ft.Row(
                    [
                        ft.CircleAvatar(
                            foreground_image_src=profile.avatar_url,
                            radius=14,
                            content=ft.Text(profile.login[:1].upper(), size=12),
                        ),
                        ft.Text(profile.login, size=14, color=palette.fg_default),
                        ft.TextButton("Sign out", on_click=lambda e: on_logout()),
                    ],
                    spacing=8,
                    tight=True,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding.symmetric(horizontal=24, vertical=10),
        bgcolor=palette.canvas_subtle,
        border=ft.Border.only(bottom=ft.BorderSide(BORDER_WIDTH, palette.border_default)),
    )


def shell(
    profile: UserProfile,
    palette: Palette,
    active: str,
    body: ft.Control,
    on_navigate: Callable[[str], None],
    on_logout: Callable[[], None],
) -> ft.Column:
    return ft.Container(
        content=ft.Column(
            [
                top_bar(profile, palette, active, on_navigate, on_logout),
                ft.Container(
                    content=body,
                    expand=True,
                    padding=ft.Padding.symmetric(horizontal=24, vertical=24),
                ),
            ],
            spacing=0,
            expand=True,
        ),
        bgcolor=palette.canvas_default,
        expand=True,
    )
