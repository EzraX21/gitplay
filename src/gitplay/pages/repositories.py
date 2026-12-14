from __future__ import annotations

from collections.abc import Callable

import flet as ft

from gitplay.api.entities import RepoSummary, UserProfile
from gitplay.ui import octicons
from gitplay.ui.components import (
    button,
    card,
    counter,
    heading,
    profile_sidebar,
    repo_row,
    search_input,
    text,
)
from gitplay.ui.layout import shell
from gitplay.ui.octicons import octicon
from gitplay.ui.theme import BODY, SECTION, SIDEBAR_GAP, SIDEBAR_WIDTH, SPACE_LG, SPACE_SM, Palette

OpenUrl = Callable[[str], None]
OpenRepo = Callable[[str], None]

FILTERS = [
    ("全部", None),
    ("公开", "public"),
    ("私有", "private"),
    ("源仓库", "sources"),
    ("复刻", "forks"),
]

FILTER_LABELS = {value: label for label, value in FILTERS}


def matches_filter(repo: RepoSummary, filter_value: str | None) -> bool:
    """Whether ``repo`` belongs in the tab named by ``filter_value``.

    These are the same buckets github.com uses on its repositories page:
    Sources are repositories you own that are not forks, Forks are your forks.
    """
    if filter_value is None:
        return True
    if filter_value == "public":
        return not repo.private
    if filter_value == "private":
        return repo.private
    if filter_value == "sources":
        return not repo.fork
    if filter_value == "forks":
        return repo.fork
    raise ValueError(f"unknown filter {filter_value!r}")


def matches_query(repo: RepoSummary, query: str) -> bool:
    """Case-insensitive match against the fields the row actually shows."""
    needle = query.strip().lower()
    if not needle:
        return True
    haystack = " ".join(part for part in (repo.full_name, repo.description, repo.language) if part)
    return needle in haystack.lower()


def visible_repos(
    repos: list[RepoSummary], *, filter_value: str | None, query: str
) -> list[RepoSummary]:
    return [
        repo for repo in repos if matches_filter(repo, filter_value) and matches_query(repo, query)
    ]


def _filter_buttons(
    active: str | None, palette: Palette, on_filter: Callable[[str | None], None]
) -> ft.Row:
    """The filter row, styled like github.com's repository toolbar buttons."""
    return ft.Row(
        [
            button(label, palette, lambda v=value: on_filter(v), active=value == active)
            for label, value in FILTERS
        ],
        spacing=SPACE_SM,
        tight=True,
    )


def _empty(palette: Palette) -> ft.Container:
    return card(
        ft.Column(
            [
                octicon(octicons.REPO, palette.fg_muted, size=24),
                heading("没有找到仓库", palette),
                text(
                    "换个筛选条件或关键词试试。",
                    palette,
                    BODY,
                    color=palette.fg_muted,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=SPACE_SM,
            tight=True,
        ),
        palette,
        padding=32,
    )


def _listing(
    repos: list[RepoSummary],
    palette: Palette,
    open_url: OpenUrl,
    on_open: OpenRepo | None,
) -> ft.Control:
    if not repos:
        return _empty(palette)
    return ft.Column(
        [repo_row(repo, palette, open_url, on_open=on_open) for repo in repos],
        spacing=0,
        tight=True,
        # rows must span the column so their bottom rule runs edge to edge
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )


def _is_mounted(control: ft.Control) -> bool:
    """Whether ``control`` is attached to a page.

    ``Control.update()`` raises when the tree is not on a page, which is the
    normal state while the view is being assembled (and in unit tests).
    """
    node: ft.Control | None = control
    while node is not None:
        if isinstance(node, ft.Page):
            return True
        node = getattr(node, "parent", None)
    return False


class RepositoriesView:
    """The repository list together with its search box and filter buttons.

    Search filters in place rather than asking the app to rebuild the page.
    A rebuild hands back a brand-new ``TextField``, so the one being typed in
    disappears and every keystroke after the first is lost.
    """

    def __init__(
        self,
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
        on_query: Callable[[str], None] | None = None,
        on_new: Callable[[], None] | None = None,
        on_open: OpenRepo | None = None,
        window_width: int | None = None,
    ) -> None:
        self.profile = profile
        self.repos = repos
        self.palette = palette
        self.open_url = open_url
        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.active_filter = active_filter
        self.query = query
        self.on_filter = on_filter or (lambda value: None)
        self.on_query = on_query or (lambda value: None)
        self.on_new = on_new or (lambda: None)
        self.on_open = on_open
        self.window_width = window_width

        self.count = counter(str(len(self.visible)), palette)
        self.listing = ft.Container(content=self._listing())
        self.search = search_input(
            query,
            palette,
            self._search_changed,
            hint="搜索仓库…",
            width=320,
        )

    @property
    def visible(self) -> list[RepoSummary]:
        return visible_repos(self.repos, filter_value=self.active_filter, query=self.query)

    def _listing(self) -> ft.Control:
        return _listing(self.visible, self.palette, self.open_url, self.on_open)

    def _search_changed(self, e: ft.Event) -> None:
        self.query = e.control.value
        # Remember the text for the next full render without triggering one.
        self.on_query(self.query)
        self._refresh()

    def _refresh(self) -> None:
        visible = self.visible
        self.count.content.value = str(len(visible))  # counter() wraps a single Text
        self.listing.content = self._listing()
        if _is_mounted(self.listing):
            self.count.update()
            self.listing.update()

    def control(self) -> ft.Control:
        header = ft.Row(
            [
                ft.Text(
                    "仓库",
                    size=SECTION.size,
                    weight=ft.FontWeight.W_600,
                    color=self.palette.fg_default,
                ),
                self.count,
            ],
            spacing=SPACE_SM,
            tight=True,
        )
        header = ft.Container(
            content=header,
            padding=ft.Padding.only(bottom=SPACE_SM),
            border=ft.Border.only(bottom=ft.BorderSide(1, self.palette.border_default)),
        )

        # github.com keeps the search box and the filter controls on one row
        toolbar = ft.Row(
            [
                ft.Container(content=self.search, expand=True),
                _filter_buttons(self.active_filter, self.palette, self.on_filter),
                button("新建", self.palette, self.on_new, primary=True),
            ],
            spacing=SPACE_SM,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        content = ft.Column(
            [
                header,
                ft.Container(height=SPACE_SM),
                toolbar,
                ft.Container(height=SPACE_LG),
                self.listing,
            ],
            spacing=0,
            expand=True,
            scroll=ft.ScrollMode.AUTO,
        )

        # GitHub's profile pages put the 296px sidebar on the left, which is why
        # the content column starts at 32 + 296 + 24 = 352px on the site.
        body = ft.Row(
            [
                ft.Container(
                    content=profile_sidebar(self.profile, self.palette, self.open_url),
                    width=SIDEBAR_WIDTH,
                ),
                ft.Container(width=SIDEBAR_GAP),
                content,
            ],
            spacing=0,
            expand=True,
            vertical_alignment=ft.CrossAxisAlignment.START,
        )
        return shell(
            self.profile,
            self.palette,
            "/repositories",
            body,
            self.on_navigate,
            self.on_logout,
            window_width=self.window_width,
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
    window_width: int | None = None,
) -> ft.Control:
    return RepositoriesView(
        profile,
        repos,
        palette,
        open_url,
        on_navigate,
        on_logout,
        active_filter=active_filter,
        query=query,
        on_filter=on_filter,
        on_query=on_search,
        on_new=on_new,
        on_open=on_open,
        window_width=window_width,
    ).control()
