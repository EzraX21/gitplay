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


def available() -> set[str]:
    return {p.stem.removesuffix("-16") for p in ICON_DIR.glob("*-16.svg")}


def octicon(name: str, color: str, size: int = 16) -> ft.Image:
    """One Octicon, tinted with ``color``.

    Raises ``FileNotFoundError`` for an unknown name so a missing asset shows up
    in tests instead of rendering as an empty box.
    """
    path = ICON_DIR / f"{name}-16.svg"
    if not path.exists():
        raise FileNotFoundError(f"no such Octicon: {name} (looked for {path})")
    return ft.Image(
        src=f"octicons/{name}-16.svg",
        width=size,
        height=size,
        color=color,
        fit=ft.BoxFit.CONTAIN,
    )
