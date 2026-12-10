from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from gitplay.api import auth, storage
from gitplay.api.entities import RepoFilter
from gitplay.api.errors import AuthorizationError
from gitplay.api.models import DeviceCode, StoredToken, expiry_after, parse_timestamp


def make_code(interval: int = 1) -> DeviceCode:
    return DeviceCode(
        device_code="dev",
        user_code="ABCD-1234",
        verification_uri="https://github.com/login/device",
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=15),
        interval=interval,
    )


@pytest.fixture(autouse=True)
def fake_client_id(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(auth.settings, "client_id", lambda: "test-client-id")


def test_stored_token_roundtrip() -> None:
    original = StoredToken(
        access_token="ghu_abc",
        refresh_token="ghr_def",
        expires_at=datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc),
        refresh_expires_at=datetime(2027, 6, 10, 12, 0, tzinfo=timezone.utc),
    )
    assert StoredToken.from_json(original.to_json()) == original


def test_stored_token_without_expiry_never_expires() -> None:
    token = StoredToken(access_token="ghu_abc")
    assert not token.expired
    assert not token.refreshable


def test_expired_token_is_refreshable_only_with_live_refresh_token() -> None:
    past = datetime.now(timezone.utc) - timedelta(hours=1)
    future = datetime.now(timezone.utc) + timedelta(days=1)
    assert StoredToken("a", "r", past, future).refreshable
    assert not StoredToken("a", None, past, future).refreshable
    assert not StoredToken("a", "r", past, past).refreshable


def test_expiry_after_handles_missing_value() -> None:
    assert expiry_after(None) is None
    assert expiry_after(28800) is not None


def test_parse_timestamp_assumes_utc_when_naive() -> None:
    assert parse_timestamp("2026-12-10T12:00:00").tzinfo is timezone.utc
    assert parse_timestamp(None) is None


def test_repo_filter_rejects_conflicting_families() -> None:
    with pytest.raises(ValueError):
        RepoFilter(type="owner", visibility="all")
    with pytest.raises(ValueError):
        RepoFilter(type="owner", affiliation="owner")
    RepoFilter(type="owner")
    RepoFilter(visibility="private", sort="updated")


def test_poll_returns_token_on_success(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(auth, "post_form", lambda url, payload: {"access_token": "ghu_x", "expires_in": 28800})
    token = auth.poll_for_token(make_code(), on_code=lambda code: None, sleep=lambda _: None)
    assert token.access_token == "ghu_x"
    assert token.expired is False


def test_poll_keeps_waiting_while_pending(monkeypatch: pytest.MonkeyPatch) -> None:
    replies = iter(
        [
            {"error": "authorization_pending"},
            {"error": "authorization_pending"},
            {"access_token": "ghu_x"},
        ]
    )
    monkeypatch.setattr(auth, "post_form", lambda url, payload: next(replies))
    token = auth.poll_for_token(make_code(), on_code=lambda code: None, sleep=lambda _: None)
    assert token.access_token == "ghu_x"


def test_slow_down_increases_interval(monkeypatch: pytest.MonkeyPatch) -> None:
    replies = iter([{"error": "slow_down", "interval": 10}, {"access_token": "ghu_x"}])
    sleeps: list[float] = []

    monkeypatch.setattr(auth, "post_form", lambda url, payload: next(replies))
    auth.poll_for_token(make_code(interval=5), on_code=lambda code: None, sleep=sleeps.append)

    assert sleeps == [5, 10]


def test_poll_raises_on_access_denied(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(auth, "post_form", lambda url, payload: {"error": "access_denied"})
    with pytest.raises(AuthorizationError):
        auth.poll_for_token(make_code(), on_code=lambda code: None, sleep=lambda _: None)


def test_poll_raises_when_device_flow_disabled(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(auth, "post_form", lambda url, payload: {"error": "device_flow_disabled"})
    with pytest.raises(AuthorizationError, match="Device Flow"):
        auth.poll_for_token(make_code(), on_code=lambda code: None, sleep=lambda _: None)


def test_poll_stops_when_code_expires(monkeypatch: pytest.MonkeyPatch) -> None:
    expired = DeviceCode("dev", "ABCD", "https://github.com/login/device", datetime.now(timezone.utc), 1)
    with pytest.raises(AuthorizationError, match="过期"):
        auth.poll_for_token(expired, on_code=lambda code: None, sleep=lambda _: None)


def test_refresh_sends_no_client_secret(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, str] = {}

    def fake_post(url: str, payload: dict[str, str]) -> dict:
        captured.update(payload)
        return {"access_token": "ghu_new", "refresh_token": "ghr_new", "expires_in": 28800}

    monkeypatch.setattr(auth, "post_form", fake_post)
    monkeypatch.setattr(auth.settings, "client_id", lambda: "cid")

    stored = StoredToken("old", "ghr_old", datetime.now(timezone.utc) - timedelta(hours=1), None)
    refreshed = auth.refresh(stored)

    assert refreshed.access_token == "ghu_new"
    assert "client_secret" not in captured
    assert captured["grant_type"] == "refresh_token"
    assert captured["refresh_token"] == "ghr_old"


def test_resolve_token_reuses_valid_stored_token(monkeypatch: pytest.MonkeyPatch) -> None:
    stored = StoredToken("ghu_valid", expires_at=datetime.now(timezone.utc) + timedelta(hours=1))
    monkeypatch.setattr(storage, "load_token", lambda: stored)
    monkeypatch.setattr(auth.storage, "load_token", lambda: stored)
    assert auth.resolve_token() == stored


def test_resolve_token_refreshes_when_expired(monkeypatch: pytest.MonkeyPatch) -> None:
    stored = StoredToken(
        "old",
        "ghr_old",
        datetime.now(timezone.utc) - timedelta(hours=1),
        datetime.now(timezone.utc) + timedelta(days=30),
    )
    saved: list[StoredToken] = []
    monkeypatch.setattr(auth.storage, "load_token", lambda: stored)
    monkeypatch.setattr(auth, "refresh", lambda token: StoredToken("ghu_new"))
    monkeypatch.setattr(auth.storage, "save_token", saved.append)

    assert auth.resolve_token().access_token == "ghu_new"
    assert saved[0].access_token == "ghu_new"


def test_resolve_token_falls_back_to_device_flow(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(auth.storage, "load_token", lambda: None)
    monkeypatch.setattr(auth, "request_device_code", make_code)
    monkeypatch.setattr(
        auth,
        "poll_for_token",
        lambda code, on_code=None, should_stop=lambda: False: StoredToken("ghu_fresh"),
    )
    saved: list[StoredToken] = []
    monkeypatch.setattr(auth.storage, "save_token", saved.append)

    assert auth.resolve_token().access_token == "ghu_fresh"
    assert saved[0].access_token == "ghu_fresh"


def test_poll_stops_when_should_stop_returns_true(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []

    def fake_post(url: str, payload: dict[str, str]) -> dict:
        calls.append("post")
        return {"error": "authorization_pending"}

    monkeypatch.setattr(auth, "post_form", fake_post)
    with pytest.raises(AuthorizationError, match="取消"):
        auth.poll_for_token(
            make_code(),
            on_code=lambda code: None,
            sleep=lambda _: None,
            should_stop=lambda: True,
        )
    assert calls == []


def test_resolve_token_passes_should_stop_through(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, object] = {}

    def fake_poll(code, on_code=None, should_stop=lambda: False):
        captured["should_stop"] = should_stop
        return StoredToken("ghu_x")

    monkeypatch.setattr(auth.storage, "load_token", lambda: None)
    monkeypatch.setattr(auth, "request_device_code", make_code)
    monkeypatch.setattr(auth, "poll_for_token", fake_poll)
    monkeypatch.setattr(auth.storage, "save_token", lambda token: None)

    marker = lambda: True
    auth.resolve_token(should_stop=marker)
    assert captured["should_stop"] is marker
