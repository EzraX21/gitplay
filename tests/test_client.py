from __future__ import annotations

from datetime import datetime, timezone

import github
import pytest

from gitplay.api import client
from gitplay.api.client import GitPlay
from gitplay.api.errors import ApiError, NotFoundError
from gitplay.api.models import StoredToken


class FakeRepo:
    full_name = "octocat/hello"
    name = "hello"
    description = None
    private = False
    archived = False
    html_url = "https://github.com/octocat/hello"
    clone_url = "https://github.com/octocat/hello.git"
    ssh_url = "git@github.com:octocat/hello.git"
    default_branch = "main"
    language = "Python"
    stargazers_count = 3
    forks_count = 1
    open_issues_count = 0
    created_at = datetime(2024, 1, 1, tzinfo=timezone.utc)
    updated_at = datetime(2024, 2, 1, tzinfo=timezone.utc)
    pushed_at = None

    class _Owner:
        login = "octocat"

    owner = _Owner()


class FakeUser:
    login = "octocat"
    name = None
    avatar_url = "https://avatars.githubusercontent.com/u/1"
    html_url = "https://github.com/octocat"
    public_repos = 8
    total_private_repos = 2
    followers = 100

    def __init__(self) -> None:
        self.received: dict = {}

    def get_repos(self, **kwargs):
        self.received = kwargs
        return [FakeRepo(), FakeRepo(), FakeRepo()][: kwargs.get("_limit", 3)]

    def create_repo(self, **kwargs):
        self.received = kwargs
        return FakeRepo()


@pytest.fixture
def play(monkeypatch: pytest.MonkeyPatch) -> GitPlay:
    monkeypatch.setattr(
        client.auth,
        "resolve_token",
        lambda on_code=None, should_stop=lambda: False: StoredToken("ghu_x"),
    )
    instance = GitPlay()
    instance._user = FakeUser()
    return instance


def test_profile_maps_fields(play: GitPlay) -> None:
    profile = play.profile()
    assert profile.login == "octocat"
    assert profile.total_private_repos == 2


def test_list_repositories_omits_unset_filters(play: GitPlay) -> None:
    play.list_repositories()
    assert play._user.received == {}


def test_list_repositories_passes_only_given_filters(play: GitPlay) -> None:
    play.list_repositories(visibility="private", sort="updated")
    assert play._user.received == {"visibility": "private", "sort": "updated"}


def test_list_repositories_respects_limit(play: GitPlay) -> None:
    assert len(play.list_repositories(limit=2)) == 2


def test_create_repository_omits_none_description(play: GitPlay) -> None:
    play.create_repository("new-repo")
    assert "description" not in play._user.received
    assert play._user.received["private"] is False
    assert play._user.received["auto_init"] is True


def test_create_repository_sends_description(play: GitPlay) -> None:
    play.create_repository("new-repo", description="hi")
    assert play._user.received["description"] == "hi"


def test_unknown_repo_becomes_not_found(play: GitPlay) -> None:
    def raise_unknown(full_name: str):
        raise github.UnknownObjectException(404, {"message": "Not Found"}, {})

    play._github.get_repo = raise_unknown
    with pytest.raises(NotFoundError, match="Not Found"):
        play.repository("octocat/missing")


def test_other_github_error_becomes_api_error(play: GitPlay) -> None:
    def raise_generic(full_name: str):
        raise github.GithubException(500, {"message": "boom"}, {})

    play._github.get_repo = raise_generic
    with pytest.raises(ApiError):
        play.repository("octocat/hello")
