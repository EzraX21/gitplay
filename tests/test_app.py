from __future__ import annotations

import asyncio
import inspect
from datetime import UTC, datetime

import flet as ft
import pytest

from gitplay.api import GitPlayError
from gitplay.api.entities import RepoSummary, UserProfile
from gitplay.app import AppState
from gitplay.ui.theme import DARK, LIGHT

NOW = datetime(2026, 12, 1, tzinfo=UTC)


class FakePage:
    def __init__(self, brightness=ft.Brightness.LIGHT) -> None:
        self.controls: list[ft.Control] = []
        self.bgcolor = None
        self.width: int | None = None
        self.platform_brightness = brightness
        self.dialogs: list[ft.Control] = []
        self.updates = 0
        self.tasks: list = []
        self.threads: list = []

    def add(self, *controls: ft.Control) -> None:
        self.controls.extend(controls)
        self.update()

    def update(self) -> None:
        self.updates += 1

    def run_task(self, handler, *args, **kwargs):
        if not inspect.iscoroutinefunction(handler):
            raise TypeError("handler must be a coroutine function")
        self.tasks.append(handler(*args, **kwargs))

    def run_thread(self, handler, *args, **kwargs) -> None:
        if inspect.iscoroutinefunction(handler):
            raise TypeError("run_thread expects a plain function")
        self.threads.append((handler, args, kwargs))

    def show_dialog(self, dialog: ft.Control) -> None:
        self.dialogs.append(dialog)

    def pop_dialog(self) -> None:
        self.dialogs.clear()

    def drain(self) -> None:
        while self.tasks:
            asyncio.run(self.tasks.pop(0))


class FakeClient:
    def __init__(
        self, repos: list[RepoSummary] | None = None, error: Exception | None = None
    ) -> None:
        self.repos = repos or []
        self.error = error

    def list_repositories(self, limit: int = 100) -> list[RepoSummary]:
        if self.error is not None:
            raise self.error
        return self.repos[:limit]


def make_profile() -> UserProfile:
    return UserProfile(
        login="octocat",
        name="The Octocat",
        avatar_url="https://avatars.githubusercontent.com/u/583231",
        html_url="https://github.com/octocat",
        public_repos=1,
        total_private_repos=0,
        followers=100,
    )


def make_repo(name: str) -> RepoSummary:
    return RepoSummary(
        full_name=f"octocat/{name}",
        name=name,
        owner="octocat",
        description=f"The {name} repository",
        private=False,
        archived=False,
        fork=False,
        html_url=f"https://github.com/octocat/{name}",
        clone_url=f"https://github.com/octocat/{name}.git",
        ssh_url=f"git@github.com:octocat/{name}.git",
        default_branch="main",
        language="Python",
        stargazers_count=3,
        forks_count=1,
        open_issues_count=0,
        created_at=NOW,
        updated_at=NOW,
        pushed_at=NOW,
    )


@pytest.fixture
def app() -> tuple[AppState, FakePage]:
    page = FakePage()
    state = AppState(page)
    state.profile = make_profile()
    state.client = FakeClient([make_repo("Hello-World")])
    return state, page


def test_reload_renders_before_repositories_arrive(app: tuple[AppState, FakePage]) -> None:
    state, page = app
    state.reload()
    assert state.loading is True
    assert page.controls
    assert page.threads


def test_repositories_replace_the_loading_dashboard(app: tuple[AppState, FakePage]) -> None:
    state, page = app
    state.reload()
    handler, args, kwargs = page.threads.pop()
    handler(*args, **kwargs)
    page.drain()
    assert state.loading is False
    assert [repo.name for repo in state.repos] == ["Hello-World"]
    assert page.bgcolor == LIGHT.canvas_default


def test_load_failure_renders_the_error_state(app: tuple[AppState, FakePage]) -> None:
    state, page = app
    state.client = FakeClient(error=GitPlayError("boom"))
    state.reload()
    handler, args, kwargs = page.threads.pop()
    handler(*args, **kwargs)
    page.drain()
    assert state.load_error == "boom"
    assert state.loading is False
    assert page.controls


def test_navigate_switches_to_repositories(app: tuple[AppState, FakePage]) -> None:
    state, page = app
    state.reload()
    page.threads.clear()
    state.navigate("/repositories")
    assert state.route == "/repositories"
    assert page.controls


def test_open_repository_renders_detail_and_unknown_falls_back(
    app: tuple[AppState, FakePage],
) -> None:
    state, page = app
    state.repos = [make_repo("Hello-World")]
    state.open_repository("octocat/Hello-World")
    assert state.selected_repo == "octocat/Hello-World"
    state.open_repository("octocat/missing")
    assert state.selected_repo is None
    assert page.controls


def test_brightness_change_rerenders_with_dark_palette(app: tuple[AppState, FakePage]) -> None:
    state, page = app
    state.reload()
    page.threads.clear()
    page.platform_brightness = ft.Brightness.DARK
    state.on_brightness_change(None)
    assert page.bgcolor == DARK.canvas_default


def test_resize_rerenders_only_when_the_layout_actually_changes(
    app: tuple[AppState, FakePage], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two things drive a rebuild: the 1280 column cap and the type scale."""
    state, page = app
    renders: list[None] = []
    monkeypatch.setattr(state, "render_current", lambda: renders.append(None))

    page.width = 1280  # same width class as the initial render
    state.on_resize(None)
    assert renders == []

    page.width = 1600  # column stays 1280, but the type scale grows
    state.on_resize(None)
    assert len(renders) == 1

    page.width = 1500  # same column, same clamped scale -> nothing to do
    state.on_resize(None)
    assert len(renders) == 1

    page.width = 800  # narrower than 1280, so the column changes
    state.on_resize(None)
    assert len(renders) == 2
