from __future__ import annotations

from collections.abc import Callable

import flet as ft

from gitplay.ui.theme import BORDER_WIDTH, RADIUS, Palette

LANGUAGE_COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Rust": "#dea584",
    "Go": "#00ADD8",
    "C": "#555555",
    "C++": "#f34b7d",
    "Java": "#b07219",
    "Ruby": "#701516",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "Shell": "#89e051",
    "Swift": "#F05138",
    "Kotlin": "#A97BFF",
    "Dart": "#00B4AB",
    "Vue": "#41b883",
    "PHP": "#4F5D95",
    "Lua": "#000080",
    "Zig": "#ec915c",
}

DEFAULT_LANGUAGE_COLOR = "#8B949E"

OpenUrl = Callable[[str], None]


def language_color(language: str) -> str:
    return LANGUAGE_COLORS.get(language, DEFAULT_LANGUAGE_COLOR)


def muted(text: str, palette: Palette, *, size: int = 14) -> ft.Text:
    return ft.Text(text, size=size, color=palette.fg_muted)


def heading(text: str, palette: Palette, *, size: int = 16) -> ft.Text:
    return ft.Text(text, size=size, weight=ft.FontWeight.W_600, color=palette.fg_default)


def link(text: str, url: str, palette: Palette, open_url: OpenUrl, *, size: int = 14) -> ft.Text:
    return ft.Text(
        text,
        size=size,
        color=palette.fg_link,
        weight=ft.FontWeight.W_600,
        on_tap=lambda e: open_url(url),
    )


def action_link(
    text: str,
    palette: Palette,
    on_click: Callable[[], None],
    *,
    size: int = 14,
) -> ft.Text:
    return ft.Text(
        text,
        size=size,
        color=palette.fg_link,
        weight=ft.FontWeight.W_600,
        on_tap=lambda e: on_click(),
    )


def card(content: ft.Control, palette: Palette, *, padding: int = 16) -> ft.Container:
    return ft.Container(
        content=content,
        padding=padding,
        bgcolor=palette.canvas_default,
        border=ft.Border.all(BORDER_WIDTH, palette.border_default),
        border_radius=RADIUS,
    )


def pill(text: str, palette: Palette, *, color: str | None = None) -> ft.Container:
    return ft.Container(
        content=ft.Text(text, size=12, color=color or palette.fg_muted),
        border=ft.Border.all(BORDER_WIDTH, palette.border_default),
        border_radius=20,
        padding=ft.Padding.symmetric(horizontal=7, vertical=1),
    )


def counter(text: str, palette: Palette) -> ft.Container:
    return ft.Container(
        content=ft.Text(text, size=12, weight=ft.FontWeight.W_600, color=palette.fg_default),
        bgcolor=palette.canvas_subtle,
        border=ft.Border.all(BORDER_WIDTH, palette.border_default),
        border_radius=20,
        padding=ft.Padding.symmetric(horizontal=8, vertical=1),
    )


def icon_text(icon: str, text: str, palette: Palette, *, size: int = 12) -> ft.Row:
    return ft.Row(
        [
            ft.Icon(icon, size=size + 2, color=palette.fg_muted),
            ft.Text(text, size=size, color=palette.fg_muted),
        ],
        spacing=4,
        tight=True,
    )


def repo_row(
    repo,
    palette: Palette,
    open_url: OpenUrl,
    *,
    on_open: Callable[[str], None] | None = None,
) -> ft.Container:
    meta: list[ft.Control] = []
    if repo.language:
        meta.append(
            ft.Row(
                [
                    ft.Container(
                        width=12, height=12, bgcolor=language_color(repo.language), border_radius=6
                    ),
                    ft.Text(repo.language, size=12, color=palette.fg_muted),
                ],
                spacing=4,
                tight=True,
            )
        )
    if repo.stargazers_count:
        meta.append(icon_text(ft.Icons.STAR_BORDER, str(repo.stargazers_count), palette))
    if repo.forks_count:
        meta.append(icon_text(ft.Icons.CALL_SPLIT, str(repo.forks_count), palette))

    title: list[ft.Control] = [ft.Icon(ft.Icons.BOOK_OUTLINED, size=16, color=palette.fg_muted)]
    if on_open is not None:
        title.append(ft.Text(repo.name, size=16, weight=ft.FontWeight.W_600, color=palette.fg_link))
    else:
        title.append(link(repo.name, repo.html_url, palette, open_url, size=16))
    if repo.private:
        title.append(pill("Private", palette))
    if repo.archived:
        title.append(pill("Archived", palette))

    body: list[ft.Control] = [ft.Row(title, spacing=8, tight=True)]
    if repo.description:
        body.append(ft.Text(repo.description, size=13, color=palette.fg_muted))
    if meta:
        body.append(ft.Row(meta, spacing=16, tight=True))

    return ft.Container(
        content=ft.Column(body, spacing=6, tight=True),
        padding=ft.Padding.symmetric(horizontal=16, vertical=12),
        border=ft.Border.only(bottom=ft.BorderSide(BORDER_WIDTH, palette.border_default)),
        on_click=(lambda e: on_open(repo.full_name)) if on_open is not None else None,
        ink=on_open is not None,
    )
