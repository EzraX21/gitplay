from __future__ import annotations

from collections.abc import Callable

import flet as ft

from gitplay.api.entities import RepoSummary, UserProfile
from gitplay.ui.components import card, counter, heading, muted, repo_row
from gitplay.ui.layout import shell
from gitplay.ui.theme import RADIUS, Palette

OpenUrl = Callable[[str], None]
OpenRepo = Callable[[str], None]

FILTERS = [
    ("All", None),
    ("Public", "public"),
    ("Private", "private"),
    ("Sources", "owner"),
    ("Forks", "member"),
]


def _filter_tabs(active: str, palette: Palette, on_filter: Callable[[str | None], None]) -> ft.Row:
    tabs = []
    for label, value in FILTERS:
        selected = value == active
        tabs.append(
            ft.Container(
                content=ft.Row(
                    [
                        ft.Text(
                            label,
                            size=14,
                            color=palette.fg_default if selected else palette.fg_muted,
                        )
                    ],
                    tight=True,
                ),
                padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                border=ft.Border.only(
                    bottom=ft.BorderSide(2, "#FD8C73" if selected else "transparent")
                ),
                on_click=lambda e, v=value: on_filter(v),
                ink=True,
            )
        )
    return ft.Row(tabs, spacing=4, tight=True)


def _toolbar(
    query: str,
    palette: Palette,
    on_search: Callable[[str], None],
    on_new: Callable[[], None],
) -> ft.Row:
    search = ft.TextField(
        value=query,
        hint_text="Find a repository…",
        width=320,
        height=34,
        text_size=14,
        content_padding=ft.Padding.symmetric(horizontal=12, vertical=6),
        border_color=palette.border_default,
        focused_border_color=palette.accent_emphasis,
        border_radius=RADIUS,
        on_change=lambda e: on_search(e.control.value),
    )
    return ft.Row(
        [
            search,
            ft.Container(expand=True),
            ft.FilledButton(
                "New",
                icon=ft.Icons.ADD,
                on_click=lambda e: on_new(),
                style=ft.ButtonStyle(
                    bgcolor=palette.success_emphasis,
                    color=palette.fg_on_emphasis,
                    shape=ft.RoundedRectangleBorder(radius=RADIUS),
                    padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                ),
            ),
        ],
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )


def _empty(palette: Palette) -> ft.Container:
    return card(
        ft.Column(
            [
                ft.Icon(ft.Icons.BOOK_OUTLINED, size=32, color=palette.fg_muted),
                heading("No repositories found", palette, size=16),
                muted("Try a different filter or search term.", palette, size=13),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
            tight=True,
        ),
        palette,
        padding=32,
    )


def build(
    profile: UserProfile,
    repos: list[RepoSummary],
    palette: Palette,
    open_url: OpenUrl,
    on_navigate: Callable[[str], None],
    on_logout: Callable[[], None],
    *,
    active_filter: str | None = None,
    query: str = "",
    on_filter: Callable[[str | None], None] | None = None,
    on_search: Callable[[str], None] | None = None,
    on_new: Callable[[], None] | None = None,
    on_open: OpenRepo | None = None,
) -> ft.Control:
    on_filter = on_filter or (lambda value: None)
    on_search = on_search or (lambda value: None)
    on_new = on_new or (lambda: None)

    visible = repos
    if query:
        needle = query.lower()
        visible = [
            repo
            for repo in visible
            if needle in repo.name.lower() or needle in (repo.description or "").lower()
        ]

    header = ft.Row(
        [
            ft.Icon(ft.Icons.BOOK_OUTLINED, size=20, color=palette.fg_default),
            heading("Repositories", palette, size=20),
            counter(str(len(visible)), palette),
        ],
        spacing=8,
        tight=True,
    )

    listing = (
        card(
            ft.Column(
                [repo_row(repo, palette, open_url, on_open=on_open) for repo in visible],
                spacing=0,
                tight=True,
            ),
            palette,
            padding=0,
        )
        if visible
        else _empty(palette)
    )

    body = ft.Column(
        [
            header,
            _filter_tabs(active_filter, palette, on_filter),
            _toolbar(query, palette, on_search, on_new),
            listing,
        ],
        spacing=16,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )

    return shell(profile, palette, "/repositories", body, on_navigate, on_logout)
