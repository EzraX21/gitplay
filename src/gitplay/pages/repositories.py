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
    ("Sources", "sources"),
    ("Forks", "forks"),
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


def _filter_tabs(
    active: str | None, palette: Palette, on_filter: Callable[[str | None], None]
) -> ft.Row:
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


def _search_field(query: str, palette: Palette, on_change) -> ft.TextField:
    return ft.TextField(
        value=query,
        hint_text="Find a repository…",
        width=320,
        height=34,
        text_size=14,
        content_padding=ft.Padding.symmetric(horizontal=12, vertical=6),
        border_color=palette.border_default,
        focused_border_color=palette.accent_emphasis,
        border_radius=RADIUS,
        on_change=on_change,
    )


def _new_button(palette: Palette, on_new: Callable[[], None]) -> ft.FilledButton:
    return ft.FilledButton(
        "New",
        icon=ft.Icons.ADD,
        on_click=lambda e: on_new(),
        style=ft.ButtonStyle(
            bgcolor=palette.success_emphasis,
            color=palette.fg_on_emphasis,
            shape=ft.RoundedRectangleBorder(radius=RADIUS),
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
        ),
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


def _listing(
    repos: list[RepoSummary],
    palette: Palette,
    open_url: OpenUrl,
    on_open: OpenRepo | None,
) -> ft.Control:
    if not repos:
        return _empty(palette)
    return card(
        ft.Column(
            [repo_row(repo, palette, open_url, on_open=on_open) for repo in repos],
            spacing=0,
            tight=True,
        ),
        palette,
        padding=0,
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
    """The repository list together with its search box and filter tabs.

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

        self.count = counter(str(len(self.visible)), palette)
        self.listing = ft.Container(content=self._listing())
        self.search = _search_field(query, palette, self._search_changed)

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
                ft.Icon(ft.Icons.BOOK_OUTLINED, size=20, color=self.palette.fg_default),
                heading("Repositories", self.palette, size=20),
                self.count,
            ],
            spacing=8,
            tight=True,
        )
        toolbar = ft.Row(
            [
                self.search,
                ft.Container(expand=True),
                _new_button(self.palette, self.on_new),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        body = ft.Column(
            [
                header,
                _filter_tabs(self.active_filter, self.palette, self.on_filter),
                toolbar,
                self.listing,
            ],
            spacing=16,
            expand=True,
            scroll=ft.ScrollMode.AUTO,
        )
        return shell(
            self.profile, self.palette, "/repositories", body, self.on_navigate, self.on_logout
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
    ).control()
