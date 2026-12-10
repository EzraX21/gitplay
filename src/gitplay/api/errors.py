class GitPlayError(Exception):
    """Base class for every error this package raises."""


class AuthorizationError(GitPlayError):
    """The device flow could not produce a usable access token."""


class ApiError(GitPlayError):
    """A GitHub API call failed."""


class NotFoundError(ApiError):
    """The requested GitHub object does not exist or is not visible to the token."""
