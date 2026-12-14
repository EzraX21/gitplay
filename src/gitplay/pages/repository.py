from __future__ import annotations

from collections.abc import Callable

import flet as ft

from gitplay.api.entities import RepoSummary, UserProfile
from gitplay.ui import octicons
from gitplay.ui.components import (
    button,
    card,
    language_dot,
    muted,
    pill,
)
from gitplay.ui.layout import shell
from gitplay.ui.octicons import octicon
from gitplay.ui.theme import (
    BODY,
    BORDER_WIDTH,
    META,
    MONO_STACK,
    NAME,
    SECTION,
    SPACE_LG,
    SPACE_MD,
    SPACE_SM,
    SPACE_XL,
    Palette,
)

OpenUrl = Callable[[str], None]


def _meta(repo: RepoSummary, palette: Palette) -> ft.Row:
    """The 12px meta line under a repo title, as on github.com."""
    items: list[ft.Control] = []
    if repo.language:
        items.append(
            ft.Row(
                [language_dot(repo.language), muted(repo.language, palette, scale=META)],
                spacing=4,
                tight=True,
            )
        )
    items.append(
        ft.Row(
            [
                octicon(octicons.STAR, palette.fg_muted),
                muted(str(repo.stargazers_count), palette, scale=META),
            ],
            spacing=4,
            tight=True,
        )
    )
    items.append(
        ft.Row(
            [
                octicon(octicons.FORK, palette.fg_muted),
                muted(str(repo.forks_count), palette, scale=META),
            ],
            spacing=4,
            tight=True,
        )
    )
    items.append(
        ft.Row(
            [
                octicon(octicons.ISSUE, palette.fg_muted),
                muted(str(repo.open_issues_count), palette, scale=META),
            ],
            spacing=4,
            tight=True,
        )
    )
    return ft.Row(items, spacing=SPACE_LG, tight=True)


def _clone_box(repo: RepoSummary, palette: Palette) -> ft.Container:
    def field(value: str) -> ft.Container:
        return ft.Container(
            content=ft.Text(
                value,
                size=META.size,
                color=palette.fg_default,
                font_family=MONO_STACK,
                selectable=True,
            ),
            bgcolor=palette.canvas_subtle,
            border=ft.Border.all(BORDER_WIDTH, palette.border_default),
            border_radius=6,
            padding=ft.Padding.symmetric(horizontal=10, vertical=8),
        )

    return ft.Column(
        [
            muted("克隆", palette, scale=META),
            field(repo.clone_url),
            ft.Container(height=SPACE_SM),
            field(repo.ssh_url),
        ],
        spacing=SPACE_SM,
        tight=True,
    )


def _info_row(label: str, value: str, palette: Palette) -> ft.Row:
    return ft.Row(
        [
            ft.Text(label, size=BODY.size, color=palette.fg_muted, width=140),
            ft.Text(value, size=BODY.size, color=palette.fg_default, expand=True),
        ],
        spacing=SPACE_SM,
        tight=True,
    )


def build(
    profile: UserProfile,
    repo: RepoSummary,
    palette: Palette,
    open_url: OpenUrl,
    on_navigate: Callable[[str], None],
    on_logout: Callable[[], None],
    *,
    window_width: int | None = None,
    on_global_search: Callable[[str], None] | None = None,
    global_search_value: str = "",
) -> ft.Control:
    badges: list[ft.Control] = []
    if repo.private:
        badges.append(pill("私有", palette))
    if repo.archived:
        badges.append(pill("已归档", palette))

    title = ft.Row(
        [
            ft.Text(
                repo.owner,
                size=NAME.size,
                weight=ft.FontWeight.W_400,
                color=palette.fg_link,
                on_tap=lambda e: open_url(f"https://github.com/{repo.owner}"),
            ),
            ft.Text("/", size=NAME.size, color=palette.fg_muted),
            ft.Text(
                repo.name,
                size=NAME.size,
                weight=ft.FontWeight.W_600,
                color=palette.fg_default,
            ),
            *badges,
        ],
        spacing=SPACE_SM,
        tight=True,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )

    description_row: list[ft.Control] = []
    if repo.description:
        description_row.append(ft.Text(repo.description, size=16, color=palette.fg_muted))

    header = ft.Column(
        [title, *description_row, _meta(repo, palette)],
        spacing=SPACE_MD,
        tight=True,
    )

    actions = ft.Row(
        [
            button(
                "在 GitHub 打开",
                palette,
                lambda: open_url(repo.html_url),
                icon=octicons.CODE,
            ),
        ],
        tight=True,
    )

    about = card(
        ft.Column(
            [
                ft.Text(
                    "关于",
                    size=SECTION.size,
                    weight=ft.FontWeight.W_600,
                    color=palette.fg_default,
                ),
                ft.Container(height=SPACE_SM),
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
            spacing=SPACE_SM,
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
            card(_clone_box(repo, palette), palette),
            about,
        ],
        spacing=SPACE_XL,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )

    return shell(
        profile,
        palette,
        "/repositories",
        body,
        on_navigate,
        on_logout,
        window_width=window_width,
    )
