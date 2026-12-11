from __future__ import annotations

from datetime import UTC, datetime

import flet as ft
import pytest

from gitplay.api.entities import RepoSummary, UserProfile
from gitplay.pages import dashboard, repositories, repository
from gitplay.ui.components import language_color
from gitplay.ui.theme import DARK, LIGHT, palette_for

NOW = datetime(2026, 12, 1, tzinfo=UTC)


def make_profile() -> UserProfile:
    return UserProfile(
        login="octocat",
        name="The Octocat",
        avatar_url="https://avatars.githubusercontent.com/u/583231",
        html_url="https://github.com/octocat",
        public_repos=8,
        total_private_repos=2,
        followers=100,
    )


def make_repo(
    name: str, language: str | None = "Python", private: bool = False, stars: int = 0
) -> RepoSummary:
    return RepoSummary(
        full_name=f"octocat/{name}",
        name=name,
        owner="octocat",
        description=f"The {name} repository",
        private=private,
        archived=False,
        fork=False,
        html_url=f"https://github.com/octocat/{name}",
        clone_url=f"https://github.com/octocat/{name}.git",
        ssh_url=f"git@github.com:octocat/{name}.git",
        default_branch="main",
        language=language,
        stargazers_count=stars,
        forks_count=0,
        open_issues_count=0,
        created_at=NOW,
        updated_at=NOW,
        pushed_at=NOW,
    )


@pytest.fixture
def repos() -> list[RepoSummary]:
    return [
        make_repo("Hello-World", "Python", stars=120),
        make_repo("Spoon-Knife", "HTML"),
        make_repo("secret", "Rust", private=True),
        make_repo("nolang", None),
    ]


@pytest.mark.parametrize("palette", [LIGHT, DARK])
def test_dashboard_builds_in_both_palettes(repos: list[RepoSummary], palette) -> None:
    control = dashboard.build(
        make_profile(), repos, palette, lambda url: None, lambda route: None, lambda: None
    )
    assert control is not None


@pytest.mark.parametrize("palette", [LIGHT, DARK])
def test_repositories_builds_in_both_palettes(repos: list[RepoSummary], palette) -> None:
    control = repositories.build(
        make_profile(), repos, palette, lambda url: None, lambda route: None, lambda: None
    )
    assert control is not None


@pytest.mark.parametrize("palette", [LIGHT, DARK])
def test_repository_detail_builds_in_both_palettes(repos: list[RepoSummary], palette) -> None:
    control = repository.build(
        make_profile(), repos[0], palette, lambda url: None, lambda route: None, lambda: None
    )
    assert control is not None


def walk(control: ft.Control):
    """Yield every control in the tree, depth first."""
    yield control
    for attr in ("content", "controls", "title", "actions", "text"):
        value = getattr(control, attr, None)
        if isinstance(value, list):
            for child in value:
                if isinstance(child, ft.Control):
                    yield from walk(child)
        elif isinstance(value, ft.Control):
            yield from walk(value)


def texts(control: ft.Control) -> list[str]:
    return [c.value for c in walk(control) if isinstance(c, ft.Text) and c.value]


def find_text(control: ft.Control, needle: str) -> ft.Text | None:
    for c in walk(control):
        if isinstance(c, ft.Text) and c.value and needle in c.value:
            return c
    return None


def find_button(control: ft.Control, label: str) -> ft.Control | None:
    """Find the clickable control whose label is exactly ``label``.

    Handles both shapes Flet gives us: a control wrapping a ``Text`` (the
    toolbar buttons), and the material buttons that keep the label as a plain
    string in ``content``.
    """
    for c in walk(control):
        if getattr(c, "on_click", None) is None:
            continue
        content = getattr(c, "content", None)
        if isinstance(content, str) and content == label:
            return c
        if isinstance(content, ft.Text) and content.value == label:
            return c
        if any(isinstance(k, ft.Text) and k.value == label for k in walk(c)):
            return c
    return None


@pytest.mark.parametrize("palette", [LIGHT, DARK])
def test_dashboard_loading_state(palette) -> None:
    control = dashboard.build(
        make_profile(),
        [],
        palette,
        lambda url: None,
        lambda route: None,
        lambda: None,
        loading=True,
    )
    assert find_text(control, "正在加载仓库…") is not None


@pytest.mark.parametrize("palette", [LIGHT, DARK])
def test_dashboard_error_state_offers_retry(palette) -> None:
    retried: list[bool] = []
    control = dashboard.build(
        make_profile(),
        [],
        palette,
        lambda url: None,
        lambda route: None,
        lambda: None,
        error="network down",
        on_retry=lambda: retried.append(True),
    )
    assert find_text(control, "network down") is not None
    retry = find_button(control, "重试")
    assert retry is not None
    retry.on_click(None)
    assert retried == [True]


def test_dashboard_empty_state_offers_create() -> None:
    created: list[bool] = []
    control = dashboard.build(
        make_profile(),
        [],
        LIGHT,
        lambda url: None,
        lambda route: None,
        lambda: None,
        on_new=lambda: created.append(True),
    )
    create = find_button(control, "新建仓库")
    assert create is not None
    create.on_click(None)
    assert created == [True]


def test_dashboard_repository_row_opens_detail() -> None:
    opened: list[str] = []
    control = dashboard.build(
        make_profile(),
        [make_repo("Hello-World")],
        LIGHT,
        lambda url: None,
        lambda route: None,
        lambda: None,
        on_open=opened.append,
    )
    row = next(
        c
        for c in walk(control)
        if getattr(c, "on_click", None) is not None and find_text(c, "Hello-World") is not None
    )
    row.on_click(None)
    assert opened == ["octocat/Hello-World"]


def test_dashboard_handles_empty_repository_list() -> None:
    control = dashboard.build(
        make_profile(), [], LIGHT, lambda url: None, lambda route: None, lambda: None
    )
    assert control is not None


def test_repositories_handles_empty_repository_list() -> None:
    control = repositories.build(
        make_profile(), [], LIGHT, lambda url: None, lambda route: None, lambda: None
    )
    assert find_text(control, "没有找到仓库") is not None


def test_repositories_passes_filter_to_callback() -> None:
    seen: list[str | None] = []
    control = repositories.build(
        make_profile(),
        [],
        LIGHT,
        lambda url: None,
        lambda route: None,
        lambda: None,
        on_filter=seen.append,
    )
    private_button = find_button(control, "私有")
    assert private_button is not None
    private_button.on_click(None)
    assert seen == ["private"]


def test_language_color_falls_back_for_unknown_language() -> None:
    assert language_color("Python") == "#3572A5"
    assert language_color("Brainfuck") == "#8B949E"


def test_palette_for_selects_dark() -> None:
    assert palette_for(True) is DARK
    assert palette_for(False) is LIGHT
