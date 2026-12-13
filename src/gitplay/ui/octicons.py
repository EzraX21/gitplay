"""GitHub's own Octicons, rendered from the SVGs the official package ships.

The icons are vendored from ``@primer/octicons`` (MIT) under ``assets/octicons``
at their native 16px size. Flet paints an SVG ``Image`` through its ``color``
property, so one file serves both themes.
"""

from __future__ import annotations

from pathlib import Path

import flet as ft

ASSETS = Path(__file__).resolve().parent.parent / "assets"
ICON_DIR = ASSETS / "octicons"

# names used by the app, kept in one place so a typo fails loudly
REPO = "repo"
STAR = "star"
FORK = "repo-forked"
ISSUE = "issue-opened"
ALERT = "alert"
PLUS = "plus"
PEOPLE = "people"
CODE = "code"
BOOK = "book"
CLOCK = "clock"
SEARCH = "search"
MARK_GITHUB = "mark-github"


def available() -> set[str]:
    names: set[str] = set()
    for p in ICON_DIR.glob("*-*.svg"):
        name, _, variant = p.stem.rpartition("-")
        if variant.isdigit():
            names.add(name)
    return names


def octicon(name: str, color: str, size: int = 16, *, variant: int = 16) -> ft.Image:
    """One Octicon, tinted with ``color``.

    ``variant`` picks the drawn-at size of the source file (Octicons ship 16 and
    24 pixel artwork; the 24 one stays crisp when scaled up to the 48px mark on
    the sign-in screen).

    Raises ``FileNotFoundError`` for an unknown name so a missing asset shows up
    in tests instead of rendering as an empty box.
    """
    path = ICON_DIR / f"{name}-{variant}.svg"
    if not path.exists():
        raise FileNotFoundError(f"no such Octicon: {name}-{variant} (looked for {path})")
    return ft.Image(
        src=f"octicons/{name}-{variant}.svg",
        width=size,
        height=size,
        color=color,
        fit=ft.BoxFit.CONTAIN,
    )


def mark_github(color: str, size: int = 48) -> ft.Image:
    """GitHub's mark, the logo that sits above the sign-in form on github.com."""
    return octicon(MARK_GITHUB, color, size=size, variant=24)
