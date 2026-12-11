from __future__ import annotations

from collections.abc import Callable

import flet as ft

from gitplay.api.entities import RepoSummary, UserProfile
from gitplay.ui.components import action_link, card, counter, heading, muted, repo_row
from gitplay.ui.layout import shell
from gitplay.ui.theme import Palette

OpenUrl = Callable[[str], None]
OpenRepo = Callable[[str], None]
Action = Callable[[], None]


def _stat(label: str, value: str, palette: Palette) -> ft.Container:
    return ft.Container(
        content=ft.Column(
            [
                ft.Text(value, size=22, weight=ft.FontWeight.W_600, color=palette.fg_default),
                ft.Text(label, size=12, color=palette.fg_muted),
            ],
            spacing=2,
            tight=True,
        ),
        expand=True,
        padding=ft.Padding.symmetric(horizontal=12, vertical=10),
    )


def _sidebar(profile: UserProfile, palette: Palette, open_url: OpenUrl) -> ft.Column:
    private = profile.total_private_repos or 0
    counts = f"{profile.followers} 关注者 · {profile.public_repos} 公开 · {private} 私有"
    return ft.Column(
        [
            ft.Container(
                content=ft.CircleAvatar(
                    foreground_image_src=profile.avatar_url,
                    radius=48,
                    content=ft.Text(profile.login[:1].upper(), size=32),
                ),
                alignment=ft.Alignment.CENTER,
            ),
            ft.Column(
                [
                    ft.Text(
                        profile.name or profile.login,
                        size=20,
                        weight=ft.FontWeight.W_600,
                        color=palette.fg_default,
                    ),
                    ft.Text(profile.login, size=16, color=palette.fg_muted),
                ],
                spacing=2,
                tight=True,
            ),
            muted(counts, palette, size=13),
            ft.Row(
                [
                    action_link("查看主页", palette, lambda: open_url(profile.html_url), size=13),
                ],
                tight=True,
            ),
        ],
        spacing=12,
        tight=True,
    )


def _status_block(content: ft.Control) -> ft.Container:
    return ft.Container(content=content, padding=16)


def _loading_block(palette: Palette) -> ft.Container:
    return _status_block(
        ft.Row(
            [
                ft.ProgressRing(width=16, height=16, stroke_width=2, color=palette.fg_muted),
                muted("正在加载仓库…", palette, size=13),
            ],
            spacing=8,
            tight=True,
        )
    )


def _error_block(message: str, palette: Palette, on_retry: Action | None) -> ft.Container:
    controls: list[ft.Control] = [
        ft.Icon(ft.Icons.ERROR_OUTLINE, size=28, color=palette.fg_danger),
        heading("无法加载仓库", palette, size=14),
        muted(message, palette, size=12),
    ]
    if on_retry is not None:
        controls.append(ft.TextButton("重试", on_click=lambda e: on_retry()))
    return _status_block(
        ft.Column(
            controls,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=6,
            tight=True,
        )
    )


def _empty_block(palette: Palette, on_new: Action | None) -> ft.Container:
    controls: list[ft.Control] = [
        ft.Icon(ft.Icons.BOOK_OUTLINED, size=28, color=palette.fg_muted),
        heading("还没有仓库", palette, size=14),
        muted("新建一个仓库后就会出现在这里。", palette, size=13),
    ]
    if on_new is not None:
        controls.append(
            ft.FilledButton(
                "新建仓库",
                icon=ft.Icons.ADD,
                on_click=lambda e: on_new(),
                style=ft.ButtonStyle(
                    bgcolor=palette.success_emphasis,
                    color=palette.fg_on_emphasis,
                    shape=ft.RoundedRectangleBorder(radius=6),
                ),
            )
        )
    return _status_block(
        ft.Column(
            controls,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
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
                ft.VerticalDivider(width=1, thickness=1, color=palette.border_default),
                _stat("私有", stat_value(private_count), palette),
                ft.VerticalDivider(width=1, thickness=1, color=palette.border_default),
                _stat("星标", stat_value(total_stars), palette),
                ft.VerticalDivider(width=1, thickness=1, color=palette.border_default),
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
                            heading("最近活动", palette, size=14),
                            ft.Container(expand=True),
                            action_link(
                                "查看全部",
                                palette,
                                lambda: on_navigate("/repositories"),
                                size=12,
                            ),
                        ],
                    ),
                    padding=ft.Padding.only(bottom=8),
                ),
                *activity,
            ],
            spacing=0,
            tight=True,
        ),
        palette,
        padding=0,
    )

    languages: dict[str, int] = {}
    for repo in repos:
        if repo.language:
            languages[repo.language] = languages.get(repo.language, 0) + 1
    top_languages = sorted(languages.items(), key=lambda kv: kv[1], reverse=True)[:6]

    language_rows: list[ft.Control] = [
        ft.Row(
            [
                counter(str(count), palette),
                ft.Text(name, size=13, color=palette.fg_default),
            ],
            spacing=8,
            tight=True,
        )
        for name, count in top_languages
    ]
    if loading:
        language_rows = [muted("加载中…", palette, size=13)]
    elif not language_rows and error and not repos:
        language_rows = [muted("不可用", palette, size=13)]
    elif not language_rows:
        language_rows = [muted("未检测到语言", palette, size=13)]

    language_card = card(
        ft.Column(
            [
                ft.Container(
                    content=heading("语言", palette, size=14),
                    padding=ft.Padding.only(bottom=8),
                ),
                *language_rows,
            ],
            spacing=8,
            tight=True,
        ),
        palette,
    )

    body = ft.Row(
        [
            ft.Container(
                content=_sidebar(profile, palette, open_url),
                width=260,
                padding=ft.Padding.only(right=24),
            ),
            ft.Column(
                [
                    ft.Row(
                        [
                            ft.Icon(ft.Icons.DASHBOARD, size=20, color=palette.fg_default),
                            heading("概览", palette, size=20),
                        ],
                        spacing=8,
                        tight=True,
                    ),
                    stats,
                    recent_card,
                    language_card,
                ],
                spacing=16,
                expand=True,
                scroll=ft.ScrollMode.AUTO,
            ),
        ],
        spacing=0,
        expand=True,
        vertical_alignment=ft.CrossAxisAlignment.START,
    )

    return shell(profile, palette, "/", body, on_navigate, on_logout)
