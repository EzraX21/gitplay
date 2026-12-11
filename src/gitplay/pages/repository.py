from __future__ import annotations

from collections.abc import Callable

import flet as ft

from gitplay.api.entities import RepoSummary, UserProfile
from gitplay.ui.components import card, heading, icon_text, link, muted, pill
from gitplay.ui.layout import shell
from gitplay.ui.theme import BORDER_WIDTH, MONO_STACK, RADIUS, Palette

OpenUrl = Callable[[str], None]


def _meta(repo: RepoSummary, palette: Palette) -> ft.Row:
    items: list[ft.Control] = []
    if repo.language:
        items.append(icon_text(ft.Icons.CIRCLE, repo.language, palette, size=13))
    items.append(
        icon_text(ft.Icons.STAR_BORDER, f"{repo.stargazers_count} stars", palette, size=13)
    )
    items.append(icon_text(ft.Icons.CALL_SPLIT, f"{repo.forks_count} forks", palette, size=13))
    items.append(
        icon_text(ft.Icons.ERROR_OUTLINE, f"{repo.open_issues_count} issues", palette, size=13)
    )
    return ft.Row(items, spacing=16, tight=True)


def _clone_box(repo: RepoSummary, palette: Palette) -> ft.Container:
    return ft.Container(
        content=ft.Column(
            [
                muted("Clone", palette, size=12),
                ft.Container(
                    content=ft.Text(
                        repo.clone_url,
                        size=12,
                        color=palette.fg_default,
                        font_family=MONO_STACK,
                        selectable=True,
                    ),
                    bgcolor=palette.canvas_subtle,
                    border=ft.Border.all(BORDER_WIDTH, palette.border_default),
                    border_radius=RADIUS,
                    padding=ft.Padding.symmetric(horizontal=10, vertical=8),
                ),
                ft.Container(height=6),
                ft.Container(
                    content=ft.Text(
                        repo.ssh_url,
                        size=12,
                        color=palette.fg_default,
                        font_family=MONO_STACK,
                        selectable=True,
                    ),
                    bgcolor=palette.canvas_subtle,
                    border=ft.Border.all(BORDER_WIDTH, palette.border_default),
                    border_radius=RADIUS,
                    padding=ft.Padding.symmetric(horizontal=10, vertical=8),
                ),
            ],
            spacing=6,
            tight=True,
        ),
    )


def _info_row(label: str, value: str, palette: Palette) -> ft.Row:
    return ft.Row(
        [
            ft.Text(label, size=13, color=palette.fg_muted, width=140),
            ft.Text(value, size=13, color=palette.fg_default, expand=True),
        ],
        spacing=8,
        tight=True,
    )


def build(
    profile: UserProfile,
    repo: RepoSummary,
    palette: Palette,
    open_url: OpenUrl,
    on_navigate: Callable[[str], None],
    on_logout: Callable[[], None],
) -> ft.Control:
    badges: list[ft.Control] = []
    if repo.private:
        badges.append(pill("Private", palette))
    if repo.archived:
        badges.append(pill("Archived", palette))

    header = ft.Column(
        [
            ft.Row(
                [
                    ft.Icon(ft.Icons.BOOK_OUTLINED, size=20, color=palette.fg_muted),
                    link(
                        repo.owner, f"https://github.com/{repo.owner}", palette, open_url, size=20
                    ),
                    ft.Text("/", size=20, color=palette.fg_muted),
                    ft.Text(
                        repo.name, size=20, weight=ft.FontWeight.W_600, color=palette.fg_default
                    ),
                    *badges,
                ],
                spacing=6,
                tight=True,
            ),
            muted(repo.description, palette, size=14) if repo.description else ft.Container(),
            _meta(repo, palette),
        ],
        spacing=10,
        tight=True,
    )

    actions = ft.Row(
        [
            ft.OutlinedButton(
                "Open on GitHub",
                icon=ft.Icons.OPEN_IN_NEW,
                on_click=lambda e: open_url(repo.html_url),
                style=ft.ButtonStyle(
                    color=palette.fg_default,
                    shape=ft.RoundedRectangleBorder(radius=RADIUS),
                    side=ft.BorderSide(BORDER_WIDTH, palette.border_default),
                ),
            ),
        ],
        tight=True,
    )

    details = card(
        ft.Column(
            [
                heading("About", palette, size=14),
                ft.Container(height=4),
                _info_row("Default branch", repo.default_branch, palette),
                _info_row("Created", repo.created_at.strftime("%Y-%m-%d"), palette),
                _info_row("Last updated", repo.updated_at.strftime("%Y-%m-%d"), palette),
                _info_row(
                    "Last push",
                    repo.pushed_at.strftime("%Y-%m-%d") if repo.pushed_at else "—",
                    palette,
                ),
                _info_row("Visibility", "Private" if repo.private else "Public", palette),
            ],
            spacing=8,
            tight=True,
        ),
        palette,
    )

    body = ft.Column(
        [
            ft.Row(
                [
                    ft.TextButton(
                        "← Back to repositories", on_click=lambda e: on_navigate("/repositories")
                    ),
                ],
                tight=True,
            ),
            header,
            actions,
            card(_clone_box(repo, palette).content, palette),
            details,
        ],
        spacing=16,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )

    return shell(profile, palette, "/repositories", body, on_navigate, on_logout)
