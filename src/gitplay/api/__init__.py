"""Public surface of the GitHub client layer.

``auth`` and ``client`` import ``gitplay.api.settings``/``storage`` while this
module imports them back, which is a static import cycle (and a real one for
type checkers). Re-exporting them lazily through ``__getattr__`` keeps the
convenient ``from gitplay.api import GitPlay`` spelling without the cycle.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from gitplay.api.entities import RepoFilter, RepoSummary, UserProfile
from gitplay.api.errors import ApiError, AuthorizationError, GitPlayError, NotFoundError

__all__ = [
    "ApiError",
    "AuthorizationError",
    "GitPlay",
    "GitPlayError",
    "NotFoundError",
    "RepoFilter",
    "RepoSummary",
    "UserProfile",
    "login",
    "logout",
]

if TYPE_CHECKING:  # lets type checkers see the lazily exported names
    from gitplay.api.auth import logout
    from gitplay.api.client import GitPlay, login

# names that live in modules which import this package back
_LAZY = {
    "GitPlay": "gitplay.api.client",
    "login": "gitplay.api.client",
    "logout": "gitplay.api.auth",
}


def __getattr__(name: str) -> Any:
    """Import a lazily exported name on first access (PEP 562)."""
    module_name = _LAZY.get(name)
    if module_name is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    from importlib import import_module

    return getattr(import_module(module_name), name)
