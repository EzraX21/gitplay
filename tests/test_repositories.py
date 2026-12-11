from __future__ import annotations

import flet as ft
import pytest

from gitplay.api.entities import RepoSummary, UserProfile
from gitplay.pages.repositories import (
    FILTERS,
    RepositoriesView,
    matches_filter,
    matches_query,
    visible_repos,
)
from gitplay.ui.theme import LIGHT

from .test_pages import make_profile, make_repo


def with_flags(name: str, *, private: bool = False, fork: bool = False) -> RepoSummary:
    base = make_repo(name)
    return RepoSummary(
        full_name=base.full_name,
        name=base.name,
        owner=base.owner,
        description=base.description,
        private=private,
        archived=base.archived,
        fork=fork,
        html_url=base.html_url,
        clone_url=base.clone_url,
        ssh_url=base.ssh_url,
        default_branch=base.default_branch,
        language=base.language,
        stargazers_count=base.stargazers_count,
        forks_count=base.forks_count,
        open_issues_count=base.open_issues_count,
        created_at=base.created_at,
        updated_at=base.updated_at,
        pushed_at=base.pushed_at,
    )


@pytest.fixture
def sample() -> list[RepoSummary]:
    return [
        with_flags("open-source"),
        with_flags("secret", private=True),
        with_flags("my-fork", fork=True),
        with_flags("private-fork", private=True, fork=True),
    ]


def names(repos: list[RepoSummary]) -> list[str]:
    return [repo.name for repo in repos]


def test_every_filter_bucket_selects_the_right_repositories(sample: list[RepoSummary]) -> None:
    assert names(visible_repos(sample, filter_value=None, query="")) == [
        "open-source",
        "secret",
        "my-fork",
        "private-fork",
    ]
    assert names(visible_repos(sample, filter_value="public", query="")) == [
        "open-source",
        "my-fork",
    ]
    assert names(visible_repos(sample, filter_value="private", query="")) == [
        "secret",
        "private-fork",
    ]
    assert names(visible_repos(sample, filter_value="sources", query="")) == [
        "open-source",
        "secret",
    ]
    assert names(visible_repos(sample, filter_value="forks", query="")) == [
        "my-fork",
        "private-fork",
    ]


def test_every_advertised_tab_maps_to_a_known_filter() -> None:
    for _label, value in FILTERS:
        assert value is None or matches_filter(make_repo("x"), value) in (True, False)


def test_unknown_filter_is_rejected() -> None:
    with pytest.raises(ValueError, match="unknown filter"):
        matches_filter(make_repo("x"), "nonsense")


def test_filter_and_query_combine(sample: list[RepoSummary]) -> None:
    assert names(visible_repos(sample, filter_value="private", query="fork")) == ["private-fork"]


def test_query_matches_name_description_and_language(sample: list[RepoSummary]) -> None:
    assert names(visible_repos(sample, filter_value=None, query="open")) == ["open-source"]
    assert names(visible_repos(sample, filter_value=None, query="SECRET")) == ["secret"]
    assert names(visible_repos(sample, filter_value=None, query="python")) == names(sample)


def test_query_ignores_surrounding_whitespace() -> None:
    assert matches_query(make_repo("Hello-World"), "  hello  ")


def test_empty_query_keeps_everything(sample: list[RepoSummary]) -> None:
    assert visible_repos(sample, filter_value=None, query="   ") == sample


def test_view_starts_from_the_filter_it_was_given(sample: list[RepoSummary]) -> None:
    view = RepositoriesView(
        make_profile(),
        sample,
        LIGHT,
        lambda url: None,
        lambda route: None,
        lambda: None,
        active_filter="forks",
    )
    assert names(view.visible) == ["my-fork", "private-fork"]


def test_search_updates_the_list_without_rebuilding_the_page(sample: list[RepoSummary]) -> None:
    """Typing must not replace the text field: that is what dropped focus."""

    reported: list[str] = []
    view = RepositoriesView(
        make_profile(),
        sample,
        LIGHT,
        lambda url: None,
        lambda route: None,
        lambda: None,
        on_query=reported.append,
    )
    control = view.control()
    search = view.search
    listing_before = view.listing

    search.value = "fork"
    search.on_change(ft.Event("change", search))

    assert names(view.visible) == ["my-fork", "private-fork"]
    assert view.listing is listing_before, "the list container must stay mounted"
    assert reported == ["fork"]
    assert view.count.content.value == "2"
    assert control is not None


def test_searching_down_to_nothing_shows_the_empty_state(sample: list[RepoSummary]) -> None:
    view = RepositoriesView(
        make_profile(), sample, LIGHT, lambda url: None, lambda route: None, lambda: None
    )
    view.control()

    view.search.value = "no-such-repository"
    view.search.on_change(ft.Event("change", view.search))

    assert view.visible == []
    assert view.count.content.value == "0"
    assert isinstance(view.listing.content, ft.Container)


def test_build_renders_the_filtered_list(sample: list[RepoSummary]) -> None:
    from gitplay.pages import repositories

    control = repositories.build(
        make_profile(),
        sample,
        LIGHT,
        lambda url: None,
        lambda route: None,
        lambda: None,
        active_filter="private",
    )
    assert control is not None


def test_profile_fixture_is_usable() -> None:
    assert isinstance(make_profile(), UserProfile)
