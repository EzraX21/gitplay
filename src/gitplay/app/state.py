from __future__ import annotations

import flet as ft

from gitplay.api import GitPlay, GitPlayError
from gitplay.api.entities import RepoSummary, UserProfile
from gitplay.pages import dashboard, repositories, repository
from gitplay.pages.login import SignInScreen
from gitplay.ui import dialogs, layout, theme
from gitplay.ui.theme import FONT_FAMILY, META, Palette, palette_for

ROUTE_DASHBOARD = "/"
ROUTE_REPOSITORIES = "/repositories"


class AppState:
    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self.client: GitPlay | None = None
        self.profile: UserProfile | None = None
        self.repos: list[RepoSummary] = []
        self.repo_filter: str | None = None
        self.query = ""
        self.route = ROUTE_DASHBOARD
        self.selected_repo: str | None = None
        self.loading = False
        self.load_error: str | None = None
        self.repositories: repositories.RepositoriesView | None = None
        self._rendered_width = self.window_width

    @property
    def window_width(self) -> int | None:
        return getattr(self.page, "width", None)

    def on_resize(self, e: ft.Event) -> None:
        """Re-render only when the content column's width actually changes.

        github.com's container-xl stops growing at 1280, so narrowing the
        window does not need a rebuild until it drops below that.
        """
        width = self.window_width
        if layout.content_width(width) == layout.content_width(
            self._rendered_width
        ) and theme.font_scale_for(width) == theme.font_scale_for(self._rendered_width):
            return
        self._rendered_width = width
        self.render_current()

    @property
    def is_dark(self) -> bool:
        return self.page.platform_brightness == ft.Brightness.DARK

    @property
    def palette(self) -> Palette:
        return palette_for(self.is_dark)

    def on_brightness_change(self, e: ft.Event) -> None:
        self.render_current()

    def open_url(self, url: str) -> None:
        self.page.run_task(self._launch, url)

    async def _launch(self, url: str) -> None:
        await ft.UrlLauncher().launch_url(url)

    def navigate(self, route: str) -> None:
        self.route = route
        self.selected_repo = None
        self.render_current()

    def open_repository(self, full_name: str) -> None:
        self.selected_repo = full_name
        self.render_current()

    def apply_filter(self, value: str | None) -> None:
        self.repo_filter = value
        self.render_current()

    def global_search(self, value: str) -> None:
        """Search every repository, from any page.

        The header field only submits on Enter, so re-rendering here cannot
        steal focus mid-typing.
        """
        self.query = value.strip()
        self.selected_repo = None
        self.route = ROUTE_REPOSITORIES
        self.render_current()

    def remember_query(self, value: str) -> None:
        """Store the search text without re-rendering.

        The repositories view filters itself in place; re-rendering here would
        rebuild its text field and drop focus mid-typing.
        """
        self.query = value

    def render(self, body: ft.Control) -> None:
        self._rendered_width = self.window_width
        # every page reads its sizes through theme.scaled(); set the factor for
        # this window before the tree is built
        theme.set_font_scale(theme.font_scale_for(self.window_width))
        self.page.bgcolor = self.palette.canvas_default
        # undo the sign-in screen's centring; the shell fills the window
        self.page.horizontal_alignment = ft.CrossAxisAlignment.START
        self.page.vertical_alignment = ft.MainAxisAlignment.START
        self.page.controls.clear()
        self.page.add(body)

    def render_current(self) -> None:
        if self.profile is None:
            return
        if self.selected_repo and self.render_repository(self.selected_repo):
            return
        if self.route == ROUTE_REPOSITORIES:
            self.render_repositories()
        else:
            self.render_dashboard()

    def render_dashboard(self) -> None:
        if self.profile is None:
            return
        self.render(
            dashboard.build(
                self.profile,
                self.repos,
                self.palette,
                self.open_url,
                self.navigate,
                self.logout,
                on_open=self.open_repository,
                on_new=self.new_repository,
                on_retry=self.reload,
                loading=self.loading,
                error=self.load_error,
                window_width=self.window_width,
                on_global_search=self.global_search,
                global_search_value=self.query,
            )
        )

    def reload(self) -> None:
        if self.client is None:
            return
        self.loading = True
        self.load_error = None
        self.render_current()
        self.page.run_thread(self.load_repositories)

    def load_repositories(self) -> None:
        if self.client is None:
            return
        try:
            repos = self.client.list_repositories(limit=100)
        except GitPlayError as exc:
            self.page.run_task(self._load_failed, str(exc))
            return
        self.page.run_task(self._load_done, repos)

    async def _load_done(self, repos: list[RepoSummary]) -> None:
        self.repos = repos
        self.loading = False
        self.load_error = None
        self.render_current()

    async def _load_failed(self, message: str) -> None:
        self.loading = False
        self.load_error = message
        self.render_current()

    def render_repositories(self) -> None:
        if self.profile is None:
            return
        self.repositories = repositories.RepositoriesView(
            self.profile,
            self.repos,
            self.palette,
            self.open_url,
            self.navigate,
            self.logout,
            active_filter=self.repo_filter,
            query=self.query,
            on_filter=self.apply_filter,
            on_query=self.remember_query,
            on_new=self.new_repository,
            on_open=self.open_repository,
            window_width=self.window_width,
            on_global_search=self.global_search,
            global_search_value=self.query,
        )
        self.render(self.repositories.control())

    def render_repository(self, full_name: str) -> bool:
        if self.profile is None:
            return False
        repo = next((r for r in self.repos if r.full_name == full_name), None)
        if repo is None:
            self.selected_repo = None
            return False
        self.selected_repo = full_name
        self.render(
            repository.build(
                self.profile,
                repo,
                self.palette,
                self.open_url,
                self.navigate,
                self.logout,
                window_width=self.window_width,
                on_global_search=self.global_search,
                global_search_value=self.query,
            )
        )
        return True

    def new_repository(self) -> None:
        self.page.run_task(self._new_repository)

    async def _new_repository(self) -> None:
        palette = self.palette
        name_field = dialogs.text_field(palette, "仓库名称", autofocus=True)
        description_field = dialogs.text_field(palette, "描述", multiline=2)
        private_switch = ft.Switch(label="私有", value=False, active_color=palette.success_emphasis)
        error = ft.Text("", color=palette.fg_danger, size=META.size, font_family=FONT_FAMILY)

        def create() -> None:
            name = name_field.value.strip()
            if not name:
                error.value = "请输入仓库名称。"
                error.update()
                return
            self.page.pop_dialog()
            self.page.run_thread(
                self._create_repository,
                name,
                description_field.value.strip(),
                private_switch.value,
            )

        self.page.show_dialog(
            dialogs.dialog(
                palette,
                title="新建仓库",
                body=[name_field, description_field, private_switch, error],
                actions=[
                    dialogs.button("取消", palette, lambda: self.page.pop_dialog()),
                    dialogs.button("创建", palette, create, primary=True),
                ],
            )
        )

    def _create_repository(self, name: str, description: str, private: bool) -> None:
        if self.client is None:
            return
        try:
            created = self.client.create_repository(
                name, description=description or None, private=private
            )
        except GitPlayError as exc:
            self.page.run_task(self._report, f"创建仓库失败：{exc}")
            return
        self.page.run_task(self._after_create, created)

    async def _after_create(self, repo: RepoSummary) -> None:
        self.repos = [repo, *self.repos]
        self.page.show_dialog(ft.SnackBar(ft.Text(f"已创建 {repo.full_name}")))
        self.selected_repo = None
        self.route = ROUTE_REPOSITORIES
        self.render_current()

    async def _report(self, message: str) -> None:
        self.page.show_dialog(ft.SnackBar(ft.Text(message)))

    def logout(self) -> None:
        from gitplay.api import logout as clear_token

        try:
            clear_token()
        except GitPlayError as exc:
            self.page.show_dialog(ft.SnackBar(ft.Text(f"退出登录失败：{exc}")))
            return
        self.client = None
        self.profile = None
        self.repos = []
        self.selected_repo = None
        self.loading = False
        self.load_error = None
        show_login(self.page)


def _login_brightness(page: ft.Page, e: ft.Event) -> None:
    page.bgcolor = palette_for(page.platform_brightness == ft.Brightness.DARK).canvas_default
    page.update()


def show_login(page: ft.Page) -> None:
    def on_signed_in(client: GitPlay, profile: UserProfile) -> None:
        app = AppState(page)
        app.client = client
        app.profile = profile
        page.on_platform_brightness_change = app.on_brightness_change
        page.on_resize = app.on_resize
        app.reload()

    page.on_platform_brightness_change = lambda e: _login_brightness(page, e)
    page.controls.clear()
    palette = palette_for(page.platform_brightness == ft.Brightness.DARK)
    page.bgcolor = palette.canvas_default
    # The sign-in column is centred by the page itself; the app shell that
    # follows is an expanding container and does not need this.
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.add(SignInScreen(page, on_signed_in, palette).control())
