"""The modal card and form controls follow github.com, not Material's defaults."""

from __future__ import annotations

from datetime import UTC, datetime

import flet as ft
import pytest

from gitplay.api.models import DeviceCode
from gitplay.pages.login import DeviceDialog
from gitplay.ui import dialogs
from gitplay.ui.theme import (
    BODY,
    CONTROL_HEIGHT,
    DARK,
    FONT_FAMILY,
    LIGHT,
    RADIUS,
)
from tests.test_pages import texts, walk

CODE = DeviceCode(
    device_code="device",
    user_code="ABCD-1234",
    verification_uri="https://github.com/login/device",
    expires_at=datetime(2026, 12, 14, tzinfo=UTC),
    interval=5,
)


@pytest.mark.parametrize("palette", [LIGHT, DARK])
def test_dialog_is_a_tinted_github_card(palette) -> None:
    card = dialogs.dialog(palette, title="新建仓库", body=[ft.Text("body")], actions=[])

    assert card.modal is True
    assert card.bgcolor == palette.canvas_default
    assert card.content_padding == 0
    assert card.shape.radius == 12

    header, body, footer = card.content.content.controls
    assert header.content.value == "新建仓库"
    assert header.border.bottom.width == 1
    assert header.border.bottom.color == palette.border_default
    assert header.padding.top == 12

    assert body.padding.left == 16
    assert body.padding.top == 16

    assert footer.border.top.width == 1
    assert footer.border.top.color == palette.border_default
    assert footer.content.alignment == ft.MainAxisAlignment.END


@pytest.mark.parametrize("palette", [LIGHT, DARK])
def test_text_field_is_a_32px_form_control(palette) -> None:
    field = dialogs.text_field(palette, "仓库名称", autofocus=True)

    assert field.height == CONTROL_HEIGHT
    assert field.border_radius == RADIUS
    assert field.filled is True
    assert field.fill_color == palette.canvas_default
    assert field.border_color == palette.control_border
    assert field.focused_border_color == palette.accent_emphasis
    assert field.content_padding.left == 12
    assert field.content_padding.top == 5
    assert field.text_size == BODY.size
    assert field.text_style.font_family == FONT_FAMILY
    assert field.autofocus is True


def test_multiline_text_field_grows_past_32px() -> None:
    field = dialogs.text_field(LIGHT, "描述", multiline=True)

    assert field.multiline is True
    assert field.height is None
    assert field.min_lines == 2


def test_device_dialog_updates_the_code_and_the_link() -> None:
    dialog = DeviceDialog(LIGHT, on_cancel=lambda: None)

    dialog.show_code(CODE)
    assert dialog.code_box.content.value == "ABCD-1234"

    link = next(c for c in walk(dialog.dialog) if isinstance(c, ft.Text) and c.spans)
    span = link.spans[0]
    assert span.text == CODE.verification_uri
    assert span.url == CODE.verification_uri


def test_device_dialog_cancel_button_calls_the_callback() -> None:
    cancelled: list[bool] = []
    dialog = DeviceDialog(LIGHT, on_cancel=lambda: cancelled.append(True))

    cancel = next(
        c
        for c in walk(dialog.dialog)
        if isinstance(c, ft.Container) and c.on_click is not None and "取消" in texts(c)
    )
    cancel.on_click(None)

    assert cancelled == [True]
