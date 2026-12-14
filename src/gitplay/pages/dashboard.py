from __future__ import annotations

from collections.abc import Callable

import flet as ft

from gitplay.api.entities import RepoSummary, UserProfile
from gitplay.ui import octicons
from gitplay.ui.components import (
    action_link,
    card,
    counter,
    heading,
    language_dot,
    muted,
    profile_sidebar,
    repo_row,
)
from gitplay.ui.layout import shell
from gitplay.ui.octicons import octicon
from gitplay.ui.theme import (
    META,
    SECTION,
    SIDEBAR_GAP,
    SIDEBAR_WIDTH,
    SPACE_LG,
    SPACE_SM,
    SPACE_XL,
    Palette,
)

OpenUrl = Callable[[str], None]
OpenRepo = Callable[[str], None]
Action = Callable[[], None]


def _stat(label: str, value: str, palette: Palette) -> ft.Container:
    return ft.Container(
        content=ft.Column(
            [
                ft.Text(
                    value,
                    size=24,
                    weight=ft.FontWeight.W_600,
                    color=palette.fg_default,
                ),
                muted(label, palette, scale=META),
            ],
            spacing=SPACE_SM,
            tight=True,
        ),
        expand=True,
        padding=ft.Padding.symmetric(horizontal=SPACE_LG, vertical=SPACE_LG),
    )


def _status_block(content: ft.Control) -> ft.Container:
    return ft.Container(content=content, padding=SPACE_XL)


def _loading_block(palette: Palette) -> ft.Container:
    return _status_block(
        ft.Row(
            [
                ft.ProgressRing(width=16, height=16, stroke_width=2, color=palette.fg_muted),
                muted("正在加载仓库…", palette),
            ],
            spacing=SPACE_SM,
            tight=True,
        )
    )


def _error_block(message: str, palette: Palette, on_retry: Action | None) -> ft.Container:
    controls: list[ft.Control] = [
        octicon(octicons.ALERT, palette.fg_danger, size=24),
        heading("无法加载仓库", palette),
        muted(message, palette, scale=META),
    ]
    if on_retry is not None:
        controls.append(ft.TextButton("重试", on_click=lambda e: on_retry()))
    return _status_block(
        ft.Column(
            controls,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=SPACE_SM,
            tight=True,
        )
    )


def _empty_block(palette: Palette, on_new: Action | None) -> ft.Container:
    controls: list[ft.Control] = [
        octicon(octicons.REPO, palette.fg_muted, size=24),
        heading("还没有仓库", palette),
        muted("新建一个仓库后就会出现在这里。", palette, scale=META),
    ]
    if on_new is not None:
        controls.append(ft.TextButton("新建仓库", on_click=lambda e: on_new()))
    return _status_block(
        ft.Column(
            controls,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=SPACE_SM,
            tight=True,
        )
    )


def build(
    profile: UserProfile,
    repos: list[RepoSummary],
    palette: Palette,
    open_url: OpenUrl,
    on_navigate: Callable[[str], None],
    on_logout: Action,
    *,
    on_open: OpenRepo | None = None,
    on_new: Action | None = None,
    on_retry: Action | None = None,
    loading: bool = False,
    error: str | None = None,
    window_width: int | None = None,
    on_global_search: Callable[[str], None] | None = None,
    global_search_value: str = "",
) -> ft.Control:
    private_count = sum(1 for repo in repos if repo.private)
    total_stars = sum(repo.stargazers_count for repo in repos)
    total_forks = sum(repo.forks_count for repo in repos)
    show_numbers = bool(repos) or not (loading or error)

    def stat_value(count: int) -> str:
        return str(count) if show_numbers else "—"

    stats = card(
        ft.Row(
            [
                _stat("仓库", stat_value(len(repos)), palette),
                _stat("私有", stat_value(private_count), palette),
                _stat("星标", stat_value(total_stars), palette),
                _stat("复刻", stat_value(total_forks), palette),
            ],
            spacing=0,
        ),
        palette,
        padding=0,
    )

    recent = sorted(repos, key=lambda r: r.pushed_at or r.updated_at, reverse=True)[:6]

    if loading:
        activity: list[ft.Control] = [_loading_block(palette)]
    elif error:
        activity = [_error_block(error, palette, on_retry)]
    elif recent:
        activity = [repo_row(repo, palette, open_url, on_open=on_open) for repo in recent]
    else:
        activity = [_empty_block(palette, on_new)]

    recent_card = card(
        ft.Column(
            [
                ft.Container(
                    content=ft.Row(
                        [
                            heading("最近活动", palette),
                            ft.Container(expand=True),
                            action_link(
                                "查看全部",
                                palette,
                                lambda: on_navigate("/repositories"),
                                scale=META,
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.only(bottom=SPACE_SM),
                ),
                *activity,
            ],
            spacing=0,
            tight=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        palette,
        padding=ft.Padding.symmetric(horizontal=SPACE_LG, vertical=0),
    )

    languages: dict[str, int] = {}
    for repo in repos:
        if repo.language:
            languages[repo.language] = languages.get(repo.language, 0) + 1
    top_languages = sorted(languages.items(), key=lambda kv: kv[1], reverse=True)[:6]

    language_rows: list[ft.Control] = [
        ft.Row(
            [
                language_dot(name),
                muted(name, palette, scale=META),
                ft.Container(expand=True),
                counter(str(count), palette),
            ],
            spacing=SPACE_SM,
            tight=False,
        )
        for name, count in top_languages
    ]
    if loading:
        language_rows = [muted("加载中…", palette, scale=META)]
    elif not language_rows and error and not repos:
        language_rows = [muted("不可用", palette, scale=META)]
    elif not language_rows:
        language_rows = [muted("未检测到语言", palette, scale=META)]

    language_card = card(
        ft.Column(
            [
                ft.Container(
                    content=heading("语言", palette),
                    padding=ft.Padding.only(bottom=SPACE_SM),
                ),
                *language_rows,
            ],
            spacing=SPACE_SM,
            tight=True,
        ),
        palette,
    )

    body = ft.Row(
        [
            ft.Container(content=profile_sidebar(profile, palette, open_url), width=SIDEBAR_WIDTH),
            ft.Container(width=SIDEBAR_GAP),
            ft.Column(
                [
                    ft.Row(
                        [
                            ft.Text(
                                "概览",
                                size=SECTION.size,
                                weight=ft.FontWeight.W_600,
                                color=palette.fg_default,
                            ),
                        ],
                        tight=True,
                    ),
                    stats,
                    recent_card,
                    language_card,
                ],
                spacing=SPACE_XL,
                expand=True,
                scroll=ft.ScrollMode.AUTO,
            ),
        ],
        spacing=0,
        expand=True,
        vertical_alignment=ft.CrossAxisAlignment.START,
    )

    return shell(profile, palette, "/", body, on_navigate, on_logout, window_width=window_width)
