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
    items.append(icon_text(ft.Icons.STAR_BORDER, f"{repo.stargazers_count} 星标", palette, size=13))
    items.append(icon_text(ft.Icons.CALL_SPLIT, f"{repo.forks_count} 复刻", palette, size=13))
    items.append(
        icon_text(ft.Icons.ERROR_OUTLINE, f"{repo.open_issues_count} 议题", palette, size=13)
    )
    return ft.Row(items, spacing=16, tight=True)


def _clone_box(repo: RepoSummary, palette: Palette) -> ft.Container:
    return ft.Container(
        content=ft.Column(
            [
                muted("克隆", palette, size=12),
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
        badges.append(pill("私有", palette))
    if repo.archived:
        badges.append(pill("已归档", palette))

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
                "在 GitHub 打开",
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
                heading("关于", palette, size=14),
                ft.Container(height=4),
                _info_row("默认分支", repo.default_branch, palette),
                _info_row("创建于", repo.created_at.strftime("%Y-%m-%d"), palette),
                _info_row("最近更新", repo.updated_at.strftime("%Y-%m-%d"), palette),
                _info_row(
                    "最近推送",
                    repo.pushed_at.strftime("%Y-%m-%d") if repo.pushed_at else "—",
                    palette,
                ),
                _info_row("可见性", "私有" if repo.private else "公开", palette),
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
                        "← 返回仓库列表", on_click=lambda e: on_navigate("/repositories")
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
