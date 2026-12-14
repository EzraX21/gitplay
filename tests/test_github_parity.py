"""The app's layout numbers are github.com's numbers.

Everything asserted here was read off github.com with ``getComputedStyle`` and
``getBoundingClientRect`` at a 1280x900 viewport:

* ``github.com/<user>?tab=repositories`` — repository list, toolbar, counters
* ``github.com/<user>`` — profile sidebar, avatar, name
* ``github.com/<user>/<repo>`` — repository title, About box

If a number here changes, the screenshot in the PR should change with it.
"""

from __future__ import annotations

import flet as ft
import pytest

from gitplay.api.entities import UserProfile
from gitplay.pages import dashboard, repositories
from gitplay.ui import components, layout
from gitplay.ui.theme import (
    BODY,
    BUTTON,
    CONTROL_HEIGHT,
    COUNTER,
    COUNTER_RADIUS,
    DARK,
    LIGHT,
    META,
    NAME,
    PAGE_PADDING,
    ROW_PADDING_Y,
    SECTION,
    SIDEBAR_GAP,
    SIDEBAR_WIDTH,
)

from .test_pages import make_profile, make_repo, walk


def test_type_scale_matches_the_site() -> None:
    assert (BODY.size, BODY.weight, BODY.line_height) == (14, 400, 21)
    assert (NAME.size, NAME.weight, NAME.line_height) == (20, 600, 30)
    assert (META.size, META.weight, META.line_height) == (12, 400, 18)
    assert (SECTION.size, SECTION.weight, SECTION.line_height) == (16, 600, 24)
    assert (BUTTON.size, BUTTON.weight, BUTTON.line_height) == (14, 500, 20)
    assert (COUNTER.size, COUNTER.weight, COUNTER.line_height) == (12, 500, 18)


def test_page_gutters_and_control_height() -> None:
    assert PAGE_PADDING == 32  # container-xl px-lg-5
    assert CONTROL_HEIGHT == 32  # .form-control / .btn
    assert SIDEBAR_WIDTH == 296  # profile sidebar
    assert ROW_PADDING_Y == 24  # repository row py-4


def test_content_column_starts_where_github_puts_it() -> None:
    """github.com's repository list starts at x=352: 32 gutter + 296 + 24 gap.

    Verified against the live site: the row rule spans x 352..1247 (896 wide)
    at a 1280px viewport, and the app renders the same span.
    """
    assert PAGE_PADDING + SIDEBAR_WIDTH + SIDEBAR_GAP == 352


def test_content_column_stops_at_1280() -> None:
    assert layout.content_width(None) == 1280
    assert layout.content_width(1600) == 1280
    assert layout.content_width(1280) == 1280
    assert layout.content_width(1000) == 1000


@pytest.mark.parametrize(
    ("window_width", "expected_width"),
    [(1600, 1280), (1280, 1280), (1000, 1000), (None, 1280)],
)
def test_shell_centres_a_fixed_width_content_column(
    window_width: int | None, expected_width: int
) -> None:
    body = ft.Text("body")
    control = layout.shell(
        make_profile(),
        LIGHT,
        "/",
        body,
        lambda route: None,
        lambda: None,
        window_width=window_width,
    )

    column = next(c for c in walk(control) if isinstance(c, ft.Container) and c.content is body)
    assert column.width == expected_width

    row = next(c for c in walk(control) if isinstance(c, ft.Row) and column in c.controls)
    assert row.controls[0].expand and row.controls[2].expand
    assert row.controls[1] is column


def test_repositories_page_has_the_profile_sidebar() -> None:
    control = repositories.build(
        make_profile(),
        [make_repo("Hello-World")],
        LIGHT,
        lambda url: None,
        lambda route: None,
        lambda: None,
    )

    sidebar = next(
        c for c in walk(control) if isinstance(c, ft.Container) and c.width == SIDEBAR_WIDTH
    )
    assert sidebar is not None
    avatar = max(
        (c for c in walk(control) if isinstance(c, ft.CircleAvatar)), key=lambda c: c.radius
    )
    assert avatar.radius == 148


@pytest.mark.parametrize("palette", [LIGHT, DARK])
def test_repository_row_has_the_site_padding_and_rule(palette) -> None:
    row = components.repo_row(make_repo("Hello-World"), palette, lambda url: None)

    assert row.padding.top == ROW_PADDING_Y
    assert row.padding.bottom == ROW_PADDING_Y
    assert row.border.bottom.width == 1
    assert row.border.bottom.color == palette.border_muted


@pytest.mark.parametrize("palette", [LIGHT, DARK])
def test_repository_name_is_20px_semibold_blue(palette) -> None:
    row = components.repo_row(make_repo("Hello-World"), palette, lambda url: None)

    name = next(c for c in walk(row) if isinstance(c, ft.Text) and c.value == "Hello-World")
    assert name.size == 20
    assert name.weight == ft.FontWeight.W_600
    assert name.color == palette.fg_link


def test_counter_pill_matches_the_site() -> None:
    pill = components.counter("25", LIGHT)

    assert pill.height == 20
    assert pill.border_radius == COUNTER_RADIUS
    assert pill.bgcolor == LIGHT.counter_bg
    assert pill.padding.left == 6
    assert pill.padding.right == 6
    assert pill.content.size == 12
    assert pill.content.weight == ft.FontWeight.W_500


@pytest.mark.parametrize("palette", [LIGHT, DARK])
def test_button_is_a_32px_outlined_control(palette) -> None:
    control = components.button("新建", palette, lambda: None)

    assert control.height == CONTROL_HEIGHT
    assert control.border_radius == 6
    assert control.padding.left == 16
    assert control.padding.right == 16
    assert control.border.top.color == palette.control_border


@pytest.mark.parametrize("palette", [LIGHT, DARK])
def test_search_input_is_a_32px_form_control(palette) -> None:
    field = components.search_input("", palette, lambda e: None, hint="搜索仓库…")

    assert field.height == CONTROL_HEIGHT
    assert field.border_radius == 6
    assert field.content_padding.left == 12
    assert field.content_padding.top == 5


def test_header_is_64px_and_dark() -> None:
    bar = layout.top_bar(make_profile(), LIGHT, "/", lambda r: None, lambda: None)

    assert bar.height == layout.HEADER_HEIGHT == 64
    assert bar.bgcolor == LIGHT.canvas_emphasis


def test_dashboard_sidebar_is_296_wide_with_a_296_avatar() -> None:
    repos = [make_repo("Hello-World")]
    control = dashboard.build(
        make_profile(), repos, LIGHT, lambda url: None, lambda route: None, lambda: None
    )

    sidebar = next(
        c for c in walk(control) if isinstance(c, ft.Container) and c.width == SIDEBAR_WIDTH
    )
    assert sidebar is not None

    # the header has a small avatar too; the profile one is the big one
    avatar = max(
        (c for c in walk(control) if isinstance(c, ft.CircleAvatar)),
        key=lambda c: c.radius,
    )
    assert avatar.radius == 148  # 296 / 2


def test_profile_name_and_nickname_weights_match() -> None:
    control = dashboard.build(
        make_profile(), [], LIGHT, lambda url: None, lambda route: None, lambda: None
    )

    texts = [c for c in walk(control) if isinstance(c, ft.Text)]

    assert any(
        c.value == "The Octocat" and (c.size, c.weight) == (24, ft.FontWeight.W_600) for c in texts
    )
    # the login also appears in the header at 14px; the sidebar one is 20/300
    assert any(
        c.value == "octocat" and (c.size, c.weight) == (20, ft.FontWeight.W_300) for c in texts
    )


def test_repository_list_filters_are_rendered_as_toolbar_buttons() -> None:
    control = repositories.build(
        make_profile(),
        [make_repo("Hello-World")],
        LIGHT,
        lambda url: None,
        lambda route: None,
        lambda: None,
    )

    labels = [c.value for c in walk(control) if isinstance(c, ft.Text)]
    for label in ("全部", "公开", "私有", "源仓库", "复刻"):
        assert label in labels


def test_profile_type_scale_is_used_consistently() -> None:
    profile = UserProfile("octocat", None, "", "https://github.com/octocat", 0, 0, 0)
    control = dashboard.build(
        profile, [], LIGHT, lambda url: None, lambda route: None, lambda: None
    )

    # a profile without a name falls back to the login at display size
    sizes = {c.size for c in walk(control) if isinstance(c, ft.Text) and c.value == "octocat"}
    assert 24 in sizes


# --- container-xl -------------------------------------------------------------


def test_content_column_is_capped_at_githubs_1280() -> None:
    """github.com's container-xl is max-width 1280 and centred.

    Measured on the live site: at a 1600px viewport the container rect is
    x=160 w=1280, and the repository row spans x 512..1407 (896 wide).
    """
    from gitplay.ui.layout import CONTENT_MAX_WIDTH, content_width

    assert CONTENT_MAX_WIDTH == 1280
    assert content_width(1920) == 1280
    assert content_width(1600) == 1280
    assert content_width(1280) == 1280
    assert content_width(1000) == 1000
    assert content_width(None) == 1280


def test_shell_caps_the_column_and_centres_it_with_spacers() -> None:
    from gitplay.ui import layout

    control = layout.shell(
        make_profile(),
        LIGHT,
        "/",
        ft.Text("body"),
        lambda route: None,
        lambda: None,
        window_width=1600,
    )

    row = control.content.controls[1]
    assert isinstance(row, ft.Row)
    left, column, right = row.controls
    assert column.width == 1280
    assert left.expand is True and right.expand is True
    # the header spans the whole window, so it must not sit inside the column
    assert row.controls[0] is not control.content.controls[0]


# --- dialogs ------------------------------------------------------------------


def test_dialog_is_a_github_surface() -> None:
    from gitplay.ui import dialogs

    d = dialogs.dialog(LIGHT, title="标题", body=[ft.Text("body")], actions=[])

    assert d.bgcolor == LIGHT.canvas_default
    assert d.shape.radius == 12
    # header, body, footer
    column = d.content.content
    assert len(column.controls) == 3


def test_dialog_header_is_tinted_and_bordered() -> None:
    from gitplay.ui import dialogs

    d = dialogs.dialog(LIGHT, title="标题", body=[], actions=[])
    header = d.content.content.controls[0]

    assert header.border.bottom.color == LIGHT.border_default
    title = header.content
    assert title.size == 16 and title.weight == ft.FontWeight.W_600


def test_text_field_matches_the_form_control() -> None:
    from gitplay.ui import dialogs

    field = dialogs.text_field(LIGHT, "仓库名称")

    assert field.height == 32
    assert field.border_radius == 6
    assert field.border_color == LIGHT.control_border


# --- responsive type scale ----------------------------------------------------


def test_font_scale_is_one_at_the_reference_width() -> None:
    from gitplay.ui import theme

    assert theme.font_scale_for(1280) == 1.0
    assert theme.font_scale_for(None) == 1.0


def test_font_scale_grows_and_shrinks_with_the_window() -> None:
    from gitplay.ui import theme

    assert theme.font_scale_for(1600) == theme.MAX_FONT_SCALE
    assert theme.font_scale_for(1920) == theme.MAX_FONT_SCALE  # clamped
    assert theme.font_scale_for(800) == theme.MIN_FONT_SCALE
    assert theme.font_scale_for(400) == theme.MIN_FONT_SCALE  # clamped
    assert theme.MIN_FONT_SCALE < theme.font_scale_for(1200) < 1.0  # 0.9375


def test_scaled_returns_whole_pixels_and_never_goes_tiny() -> None:
    from gitplay.ui import theme

    theme.set_font_scale(1.125)
    assert theme.scaled(14) == 16
    assert theme.scaled(20) == 22

    theme.set_font_scale(theme.MIN_FONT_SCALE)
    assert theme.scaled(12) == 10
    assert theme.scaled(2) == 9  # floor

    theme.set_font_scale(1.0)


def test_text_helper_applies_the_current_scale() -> None:
    from gitplay.ui import theme

    theme.set_font_scale(1.125)
    try:
        assert components.text("x", LIGHT, BODY).size == 16
    finally:
        theme.set_font_scale(1.0)

    assert components.text("x", LIGHT, BODY).size == 14


# --- global search ------------------------------------------------------------


def test_header_has_a_search_box_when_a_handler_is_given() -> None:
    from gitplay.ui import layout

    with_search = layout.top_bar(
        make_profile(), LIGHT, "/", lambda r: None, lambda: None, on_search=lambda v: None
    )
    without = layout.top_bar(make_profile(), LIGHT, "/", lambda r: None, lambda: None)

    def fields(control):
        return [c for c in walk(control) if isinstance(c, ft.TextField)]

    assert len(fields(with_search)) == 1
    assert fields(without) == []


def test_search_box_submits_rather_than_filtering_per_keystroke() -> None:
    """Submitting avoids the rebuild-and-lose-focus trap of on_change."""
    from gitplay.ui import layout

    seen: list[str] = []
    box = layout.search_box(LIGHT, seen.append)

    assert box.on_change is None
    assert box.on_submit is not None

    box.value = "gitplay"
    box.on_submit(ft.Event("submit", box))
    assert seen == ["gitplay"]


def test_global_search_jumps_to_the_repository_list() -> None:
    from gitplay.app import AppState

    class Page:
        controls: list = []
        platform_brightness = ft.Brightness.LIGHT
        width = 1280

        def add(self, *c):
            self.controls.extend(c)

        def update(self):
            pass

    state = AppState(Page())
    state.profile = make_profile()
    state.repos = [make_repo("Hello-World")]
    state.selected_repo = "octocat/Hello-World"

    state.global_search("  hello  ")

    assert state.query == "hello"  # trimmed
    assert state.route == "/repositories"  # jumped to the list
    assert state.selected_repo is None  # left the detail view
