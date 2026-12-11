from __future__ import annotations

from datetime import UTC, datetime, timedelta

import keyring

from gitplay.api import storage
from gitplay.api.models import StoredToken
from gitplay.api.settings import APP_NAME, KEYRING_ACCOUNT
from tests.conftest import FakeKeyring


def test_load_returns_none_when_nothing_is_stored() -> None:
    assert storage.load_token() is None


def test_save_then_load_round_trips() -> None:
    token = StoredToken(
        access_token="ghu_abc",
        refresh_token="ghr_def",
        expires_at=datetime.now(UTC) + timedelta(hours=8),
        refresh_expires_at=datetime.now(UTC) + timedelta(days=30),
    )

    storage.save_token(token)

    assert storage.load_token() == token


def test_corrupt_entry_is_discarded_instead_of_raising(fake_keyring: FakeKeyring) -> None:
    fake_keyring.passwords[(APP_NAME, KEYRING_ACCOUNT)] = "{not json"

    assert storage.load_token() is None
    assert (APP_NAME, KEYRING_ACCOUNT) not in fake_keyring.passwords


def test_entry_without_access_token_is_discarded(fake_keyring: FakeKeyring) -> None:
    fake_keyring.passwords[(APP_NAME, KEYRING_ACCOUNT)] = '{"refresh_token": "ghr_x"}'

    assert storage.load_token() is None


def test_clear_token_is_a_no_op_when_nothing_is_stored() -> None:
    storage.clear_token()


def test_clear_token_removes_the_entry() -> None:
    storage.save_token(StoredToken(access_token="ghu_abc"))

    storage.clear_token()

    assert keyring.get_password(APP_NAME, KEYRING_ACCOUNT) is None
