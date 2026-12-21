from __future__ import annotations

from collections.abc import Callable
from typing import Any

import github

from gitplay.api import auth
from gitplay.api.entities import (
    Affiliation,
    Direction,
    RepoFilter,
    RepoSort,
    RepoSummary,
    RepoType,
    UserProfile,
    Visibility,
    repo_summary,
    user_profile,
)
from gitplay.api.errors import ApiError, NotFoundError
from gitplay.api.models import DeviceCode


def _translate(exc: Exception, context: str) -> ApiError:
    """Map a PyGithub exception onto this package's error hierarchy.

    A 404 is its own type (the UI shows a different message for it); everything
    else becomes a generic ``ApiError`` with the original text kept.
    """
    if isinstance(exc, github.UnknownObjectException):
        message = exc.data.get("message", "not found") if isinstance(exc.data, dict) else str(exc)
        return NotFoundError(f"{context}: {message}")
    return ApiError(f"{context}: {exc}")


def _set(**values: Any) -> dict[str, Any]:
    """Drop unset optional arguments.

    PyGithub asserts on ``None`` for optional parameters, so a value the caller
    did not pass has to be left out rather than sent as ``None``.
    """
    # PyGithub asserts on None for optional arguments; an unset value must be omitted.
    return {key: value for key, value in values.items() if value is not None}


class GitPlay:
    """A signed-in GitHub client.

    Thin wrapper over PyGithub: it owns the token flow and translates errors,
    but the heavy lifting (HTTP, pagination) stays in the library.
    """

    def __init__(
        self,
        lazy: bool = False,
        on_code: Callable[[DeviceCode], None] | None = None,
        should_stop: Callable[[], bool] = lambda: False,
    ) -> None:
        """Sign in (or reuse a stored token) and build the PyGithub client."""
        # Resolving the token may run the device flow, so it happens here
        # rather than at module import time.
        token = auth.resolve_token(on_code=on_code, should_stop=should_stop)
        self._github = github.Github(auth=github.Auth.Token(token.access_token), lazy=lazy)
        self._user = None

    def profile(self) -> UserProfile:
        """The authenticated user's public profile."""
        try:
            return user_profile(self._get_user())
        except github.GithubException as exc:
            raise _translate(exc, "获取用户信息失败") from exc

    def list_repositories(
        self,
        *,
        visibility: Visibility | None = None,
        affiliation: Affiliation | None = None,
        type: RepoType | None = None,
        sort: RepoSort | None = None,
        direction: Direction | None = None,
        limit: int = 100,
    ) -> list[RepoSummary]:
        """The signed-in user's repositories, newest first by GitHub's order.

        ``limit`` caps the result after fetching; PyGithub pages lazily, so a
        small limit avoids pulling the whole list.
        """
        filters = RepoFilter(
            visibility=visibility,
            affiliation=affiliation,
            type=type,
            sort=sort,
            direction=direction,
        )
        try:
            repos = self._get_user().get_repos(
                **_set(
                    visibility=filters.visibility,
                    affiliation=filters.affiliation,
                    type=filters.type,
                    sort=filters.sort,
                    direction=filters.direction,
                )
            )
            return [repo_summary(repo) for repo in repos[:limit]]
        except github.GithubException as exc:
            raise _translate(exc, "获取仓库列表失败") from exc

    def repository(self, full_name: str) -> RepoSummary:
        """One repository by ``owner/name``."""
        try:
            return repo_summary(self._github.get_repo(full_name))
        except github.GithubException as exc:
            raise _translate(exc, "获取仓库失败") from exc

    def create_repository(
        self,
        name: str,
        description: str | None = None,
        private: bool = False,
        auto_init: bool = True,
    ) -> RepoSummary:
        """Create a repository on the signed-in account."""
        try:
            repo = self._get_user().create_repo(
                name=name,
                **_set(description=description, private=private, auto_init=auto_init),
            )
            return repo_summary(repo)
        except github.GithubException as exc:
            raise _translate(exc, "创建仓库失败") from exc

    def _get_user(self):
        """The authenticated user, fetched once and cached."""
        if self._user is None:
            self._user = self._github.get_user()
        return self._user


def login(
    *,
    on_code: Callable[[DeviceCode], None] | None = None,
    should_stop: Callable[[], bool] = lambda: False,
) -> GitPlay:
    """Authenticate with GitHub's device flow and return a ready client.

    A stored token is reused (and refreshed when it is about to expire).
    Otherwise the device code is shown and the browser opened, unless
    ``on_code`` replaces that prompt. ``should_stop`` is polled between
    authorization checks so a cancelled login aborts instead of waiting for
    the device code to expire.
    """
    return GitPlay(on_code=on_code, should_stop=should_stop)
