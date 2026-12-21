from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Literal

Visibility = Literal["all", "public", "private"]
Affiliation = Literal["owner", "collaborator", "organization_member"]
RepoType = Literal["all", "owner", "public", "private", "member"]
RepoSort = Literal["created", "updated", "pushed", "full_name"]
Direction = Literal["asc", "desc"]


@dataclass(frozen=True)
class RepoFilter:
    """Filters for the authenticated user's repository list.

    GitHub rejects a request that combines ``type`` with ``visibility`` or
    ``affiliation`` (HTTP 422), so only one family may be set.
    """

    visibility: Visibility | None = None
    affiliation: Affiliation | None = None
    type: RepoType | None = None
    sort: RepoSort | None = None
    direction: Direction | None = None

    def __post_init__(self) -> None:
        """Reject the filter combination GitHub refuses with a 422."""
        # GitHub rejects the combination server-side with a 422; fail early and
        # locally so the mistake surfaces where it was made.
        if self.type is not None and (self.visibility is not None or self.affiliation is not None):
            raise ValueError("type cannot be combined with visibility or affiliation")


@dataclass(frozen=True)
class UserProfile:
    """The fields the UI shows for the signed-in account."""

    login: str
    name: str | None
    avatar_url: str
    html_url: str
    public_repos: int
    total_private_repos: int | None
    followers: int


@dataclass(frozen=True)
class RepoSummary:
    """Everything a repository row or detail page needs, already flattened.

    PyGithub objects are lazy and heavy; this is a plain snapshot so pages do
    not need the network (or the library) to render.
    """

    full_name: str
    name: str
    owner: str
    description: str | None
    private: bool
    archived: bool
    fork: bool
    html_url: str
    clone_url: str
    ssh_url: str
    default_branch: str
    language: str | None
    stargazers_count: int
    forks_count: int
    open_issues_count: int
    created_at: datetime
    updated_at: datetime
    pushed_at: datetime | None


def user_profile(user: Any) -> UserProfile:
    """Flatten a PyGithub user object into a ``UserProfile``."""
    return UserProfile(
        login=user.login,
        name=user.name,
        avatar_url=user.avatar_url,
        html_url=user.html_url,
        public_repos=user.public_repos,
        total_private_repos=user.total_private_repos,
        followers=user.followers,
    )


def repo_summary(repo: Any) -> RepoSummary:
    """Flatten a PyGithub repository object into a ``RepoSummary``."""
    return RepoSummary(
        full_name=repo.full_name,
        name=repo.name,
        owner=repo.owner.login,
        description=repo.description,
        private=repo.private,
        archived=repo.archived,
        fork=repo.fork,
        html_url=repo.html_url,
        clone_url=repo.clone_url,
        ssh_url=repo.ssh_url,
        default_branch=repo.default_branch,
        language=repo.language,
        stargazers_count=repo.stargazers_count,
        forks_count=repo.forks_count,
        open_issues_count=repo.open_issues_count,
        created_at=repo.created_at,
        updated_at=repo.updated_at,
        pushed_at=repo.pushed_at,
    )
