"""Modal dialogs, built the way GitHub builds them.

Flet's ``AlertDialog`` ships with Material's surface, elevation and text styles.
Rather than override a dozen properties, the card is built here and handed over
as the dialog's single child, so the result is a plain GitHub surface: white,
12px radius, tinted header, 16px gutters, buttons in the footer.
"""

from __future__ import annotations

import flet as ft

from gitplay.ui.components import button
from gitplay.ui.theme import (
    BODY,
    BORDER_WIDTH,
    CONTROL_HEIGHT,
    FONT_FAMILY,
    MONO_STACK,
    RADIUS,
    SECTION,
    SPACE_MD,
    SPACE_SM,
    Palette,
)

__all__ = ["button", "code_block", "dialog", "text_field"]


def dialog(
    palette: Palette,
    *,
    title: str,
    body: list[ft.Control],
    actions: list[ft.Control],
    width: int = 448,
) -> ft.AlertDialog:
    """A GitHub-style modal: white card, 12px radius, tinted header and footer."""
    return ft.AlertDialog(
        modal=True,
        bgcolor=palette.canvas_default,
        shape=ft.RoundedRectangleBorder(radius=12),
        content_padding=0,
        content=ft.Container(
            width=width,
            content=ft.Column(
                [
                    ft.Container(
                        content=ft.Text(
                            title,
                            size=SECTION.size,
                            weight=ft.FontWeight.W_600,
                            color=palette.fg_default,
                            font_family=FONT_FAMILY,
                        ),
                        padding=ft.Padding.symmetric(horizontal=16, vertical=12),
                        border=ft.Border.only(
                            bottom=ft.BorderSide(BORDER_WIDTH, palette.border_default)
                        ),
                    ),
                    ft.Container(
                        content=ft.Column(body, spacing=SPACE_MD, tight=True),
                        padding=ft.Padding.all(16),
                    ),
                    ft.Container(
                        content=ft.Row(
                            actions,
                            spacing=SPACE_SM,
                            alignment=ft.MainAxisAlignment.END,
                        ),
                        padding=ft.Padding.symmetric(horizontal=16, vertical=12),
                        border=ft.Border.only(
                            top=ft.BorderSide(BORDER_WIDTH, palette.border_default)
                        ),
                    ),
                ],
                spacing=0,
                tight=True,
            ),
        ),
    )


def code_block(value: str, palette: Palette, *, size: int = 20) -> ft.Container:
    """A verification code in a bordered, monospaced field."""
    return ft.Container(
        content=ft.Text(
            value,
            size=size,
            weight=ft.FontWeight.W_600,
            color=palette.fg_default,
            font_family=MONO_STACK,
            selectable=True,
        ),
        bgcolor=palette.canvas_subtle,
        border=ft.Border.all(BORDER_WIDTH, palette.border_default),
        border_radius=RADIUS,
        padding=ft.Padding.symmetric(horizontal=12, vertical=10),
        alignment=ft.Alignment.CENTER,
    )


def text_field(
    palette: Palette,
    label: str,
    *,
    autofocus: bool = False,
    multiline: bool = False,
) -> ft.TextField:
    """A GitHub ``.form-control``: 32px tall, 6px radius, #D1D9E0 border."""
    return ft.TextField(
        label=label,
        autofocus=autofocus,
        multiline=multiline,
        min_lines=2 if multiline else None,
        height=None if multiline else CONTROL_HEIGHT,
        text_size=BODY.size,
        text_style=ft.TextStyle(font_family=FONT_FAMILY),
        border_color=palette.control_border,
        focused_border_color=palette.accent_emphasis,
        border_radius=RADIUS,
        filled=True,
        fill_color=palette.canvas_default,
        content_padding=ft.Padding.symmetric(horizontal=12, vertical=5),
    )
