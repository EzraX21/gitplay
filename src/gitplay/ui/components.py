from __future__ import annotations

from collections.abc import Callable

import flet as ft

from gitplay.ui import octicons
from gitplay.ui.octicons import octicon
from gitplay.ui.theme import (
    AVATAR_LARGE,
    BODY,
    BORDER_WIDTH,
    BUTTON,
    CONTROL_HEIGHT,
    COUNTER,
    COUNTER_RADIUS,
    DESCRIPTION,
    DISPLAY_NAME,
    FONT_FAMILY,
    META,
    NAME,
    NICKNAME,
    RADIUS,
    ROW_PADDING_Y,
    SECTION,
    SPACE_LG,
    SPACE_SM,
    SPACE_XS,
    Palette,
    Type,
    scaled,
)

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


_WEIGHTS = {
    100: ft.FontWeight.W_100,
    200: ft.FontWeight.W_200,
    300: ft.FontWeight.W_300,
    400: ft.FontWeight.W_400,
    500: ft.FontWeight.W_500,
    600: ft.FontWeight.W_600,
    700: ft.FontWeight.W_700,
    800: ft.FontWeight.W_800,
    900: ft.FontWeight.W_900,
}


def _weight(weight: int) -> ft.FontWeight:
    return _WEIGHTS[weight]


def text(
    value: str,
    palette: Palette,
    scale: Type,
    *,
    color: str | None = None,
    selectable: bool = False,
) -> ft.Text:
    return ft.Text(
        value,
        size=scaled(scale.size),
        weight=_weight(scale.weight),
        color=color or palette.fg_default,
        font_family=FONT_FAMILY,
        selectable=selectable,
    )


def muted(value: str, palette: Palette, *, scale: Type = BODY) -> ft.Text:
    return text(value, palette, scale, color=palette.fg_muted)


def heading(value: str, palette: Palette, *, scale: Type = SECTION) -> ft.Text:
    """A section title: 16px/600 on github.com."""
    return text(value, palette, scale)


def description(value: str, palette: Palette) -> ft.Text:
    """Repository blurb: 14px, muted, 21px line height."""
    return text(value, palette, DESCRIPTION, color=palette.fg_muted)


def link(
    value: str, url: str, palette: Palette, open_url: OpenUrl, *, scale: Type = BODY
) -> ft.Text:
    return ft.Text(
        value,
        size=scaled(scale.size),
        weight=_weight(scale.weight),
        color=palette.fg_link,
        font_family=FONT_FAMILY,
        on_tap=lambda e: open_url(url),
    )


def action_link(
    value: str,
    palette: Palette,
    on_click: Callable[[], None],
    *,
    scale: Type = BODY,
) -> ft.Text:
    return ft.Text(
        value,
        size=scaled(scale.size),
        weight=_weight(scale.weight),
        color=palette.fg_link,
        font_family=FONT_FAMILY,
        on_tap=lambda e: on_click(),
    )


def profile_sidebar(
    profile,
    palette: Palette,
    open_url: Callable[[str], None],
) -> ft.Column:
    """github.com's profile sidebar: 296px avatar, 24px/600 name, 20px/300 login."""
    private = profile.total_private_repos or 0
    counts = f"{profile.followers} 关注者 · {profile.public_repos} 公开 · {private} 私有"
    return ft.Column(
        [
            ft.Row(
                [
                    ft.CircleAvatar(
                        foreground_image_src=profile.avatar_url,
                        radius=AVATAR_LARGE / 2,
                        content=ft.Text(profile.login[:1].upper(), size=96),
                    )
                ]
            ),
            ft.Container(height=SPACE_LG),
            ft.Text(
                profile.name or profile.login,
                size=DISPLAY_NAME.size,
                weight=ft.FontWeight.W_600,
                color=palette.fg_default,
            ),
            ft.Text(
                profile.login,
                size=NICKNAME.size,
                weight=ft.FontWeight.W_300,
                color=palette.fg_muted,
            ),
            ft.Container(height=SPACE_SM),
            muted(counts, palette, scale=BODY),
            ft.Container(height=SPACE_SM),
            action_link("查看主页", palette, lambda: open_url(profile.html_url)),
        ],
        spacing=2,
        tight=True,
    )


def is_mounted(control: ft.Control) -> bool:
    """Whether ``control`` is attached to a page.

    ``Control.page`` raises a RuntimeError when the tree is not mounted, so it
    cannot be used as a "is it there" check; walking the parent chain can.
    """
    node: ft.Control | None = control
    while node is not None:
        if isinstance(node, ft.Page):
            return True
        node = getattr(node, "parent", None)
    return False


def card(content: ft.Control, palette: Palette, *, padding: int = 16) -> ft.Container:
    """A GitHub ``.Box``: white surface, 1px border, 6px radius."""
    return ft.Container(
        content=content,
        padding=padding,
        bgcolor=palette.canvas_default,
        border=ft.Border.all(BORDER_WIDTH, palette.border_default),
        border_radius=RADIUS,
    )


def box_header(content: ft.Control, palette: Palette) -> ft.Container:
    """The tinted strip along the top of a ``.Box``."""
    return ft.Container(
        content=content,
        padding=ft.Padding.symmetric(horizontal=16, vertical=8),
        bgcolor=palette.canvas_subtle,
        border=ft.Border.only(bottom=ft.BorderSide(BORDER_WIDTH, palette.border_default)),
    )


def pill(value: str, palette: Palette, *, color: str | None = None) -> ft.Container:
    """A GitHub ``.Label``: 12px text in a 2em pill."""
    return ft.Container(
        content=text(value, palette, META, color=color or palette.fg_muted),
        border=ft.Border.all(BORDER_WIDTH, palette.border_default),
        border_radius=COUNTER_RADIUS,
        padding=ft.Padding.symmetric(horizontal=7, vertical=0),
    )


def counter(value: str, palette: Palette) -> ft.Container:
    """GitHub's ``.Counter``: 12px/500 on rgba(129,139,152,.12), 20px tall."""
    return ft.Container(
        content=text(value, palette, COUNTER),
        bgcolor=palette.counter_bg,
        border_radius=COUNTER_RADIUS,
        padding=ft.Padding.symmetric(horizontal=6, vertical=0),
        height=20,
        alignment=ft.Alignment.CENTER,
    )


def icon_text(icon: str, value: str, palette: Palette, *, scale: Type = META) -> ft.Row:
    """A 16px Octicon followed by its 12px label, as github.com draws meta lines."""
    return ft.Row(
        [
            octicon(icon, palette.fg_muted),
            text(value, palette, scale, color=palette.fg_muted),
        ],
        spacing=4,
        tight=True,
    )


def language_dot(language: str) -> ft.Container:
    """The 12px coloured circle GitHub puts before a language name."""
    return ft.Container(
        width=12,
        height=12,
        bgcolor=language_color(language),
        border_radius=6,
        border=ft.Border.all(BORDER_WIDTH, "#261F2328"),
    )


def button(
    label: str,
    palette: Palette,
    on_click: Callable[[], None],
    *,
    icon: str | None = None,
    primary: bool = False,
    active: bool = False,
) -> ft.Container:
    """A GitHub ``.btn``: 32px tall, 14px/500, 6px radius.

    Rendered as a Container rather than a FilledButton so the height, padding and
    border match the measured values exactly; Flet's material buttons impose
    their own minimum height and elevation.
    """
    if primary:
        bgcolor, border_color, label_color = (
            palette.success_emphasis,
            palette.success_emphasis,
            "#FFFFFF",
        )
    elif active:
        bgcolor, border_color, label_color = (
            palette.canvas_default,
            palette.fg_muted,
            palette.fg_default,
        )
    else:
        bgcolor, border_color, label_color = (
            palette.control_bg,
            palette.control_border,
            palette.fg_default,
        )

    controls: list[ft.Control] = []
    if icon is not None:
        controls.append(octicon(icon, label_color))
    controls.append(text(label, palette, BUTTON, color=label_color))

    return ft.Container(
        content=ft.Row(controls, spacing=6, tight=True),
        height=CONTROL_HEIGHT,
        padding=ft.Padding.symmetric(horizontal=16, vertical=0),
        bgcolor=bgcolor,
        border=ft.Border.all(BORDER_WIDTH, border_color),
        border_radius=RADIUS,
        alignment=ft.Alignment.CENTER,
        on_click=lambda e: on_click(),
        ink=True,
    )


def search_input(
    value: str,
    palette: Palette,
    on_change,
    *,
    hint: str,
    width: int | None = None,
) -> ft.TextField:
    """GitHub's ``.form-control``: 32px tall, 5px/12px padding, 6px radius."""
    return ft.TextField(
        value=value,
        hint_text=hint,
        width=width,
        height=CONTROL_HEIGHT,
        text_size=BODY.size,
        text_style=ft.TextStyle(font_family=FONT_FAMILY),
        content_padding=ft.Padding.symmetric(horizontal=12, vertical=5),
        border_color=palette.control_border,
        focused_border_color=palette.accent_emphasis,
        border_radius=RADIUS,
        filled=True,
        fill_color=palette.canvas_default,
        on_change=on_change,
    )


def repo_row(
    repo,
    palette: Palette,
    open_url: OpenUrl,
    *,
    on_open: Callable[[str], None] | None = None,
) -> ft.Container:
    """One row of the repository list, matching github.com's rhythm.

    Measured on the site: 24px padding, a 30px name line with a 4px gap, the
    description on its own 21px line with 8px after it, then a 12px meta line
    with 8px above it. That is 108px tall without a description and 137px with
    one, which is what github.com renders.
    """
    title: list[ft.Control] = []
    if on_open is not None:
        title.append(text(repo.name, palette, NAME, color=palette.fg_link))
    else:
        title.append(link(repo.name, repo.html_url, palette, open_url, scale=NAME))
    title.append(pill("私有" if repo.private else "公开", palette))
    if repo.archived:
        title.append(pill("已归档", palette))

    body: list[ft.Control] = [
        ft.Container(
            content=ft.Row(title, spacing=SPACE_SM, tight=True),
            padding=ft.Padding.only(bottom=SPACE_XS),
        )
    ]

    if repo.description:
        body.append(
            ft.Container(
                content=description(repo.description, palette),
                padding=ft.Padding.only(bottom=SPACE_SM),
            )
        )

    meta: list[ft.Control] = []
    if repo.language:
        meta.append(
            ft.Row(
                [language_dot(repo.language), muted(repo.language, palette, scale=META)],
                spacing=4,
                tight=True,
            )
        )
    if repo.stargazers_count:
        meta.append(icon_text(octicons.STAR, str(repo.stargazers_count), palette))
    if repo.forks_count:
        meta.append(icon_text(octicons.FORK, str(repo.forks_count), palette))
    if repo.pushed_at:
        meta.append(muted(f"更新于 {repo.pushed_at:%Y-%m-%d}", palette, scale=META))
    body.append(
        ft.Container(
            content=ft.Row(meta, spacing=SPACE_LG, tight=True),
            padding=ft.Padding.only(top=SPACE_SM),
        )
    )

    return ft.Container(
        content=ft.Column(body, spacing=0, tight=True),
        padding=ft.Padding.symmetric(horizontal=0, vertical=ROW_PADDING_Y),
        border=ft.Border.only(bottom=ft.BorderSide(BORDER_WIDTH, palette.border_muted)),
        on_click=(lambda e: on_open(repo.full_name)) if on_open is not None else None,
        ink=on_open is not None,
    )
