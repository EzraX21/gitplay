"""Shared test setup.

Every test runs with the system keyring replaced by an in-memory one. Without
this the token tests reach for a real Secret Service / Keychain / Credential
Manager, which a headless CI runner does not have: they fail with "Failed to
unlock the collection" instead of testing anything.

Only the ``keyring`` module's three functions are swapped, not ``storage``'s
wrappers, so the storage layer itself is still exercised for real.
"""

from __future__ import annotations

import pytest
from keyring.errors import PasswordDeleteError


class FakeKeyring:
    """The subset of the keyring API this project uses, backed by a dict."""

    def __init__(self) -> None:
        self.passwords: dict[tuple[str, str], str] = {}

    def get_password(self, service_name: str, username: str) -> str | None:
        return self.passwords.get((service_name, username))

    def set_password(self, service_name: str, username: str, password: str) -> None:
        self.passwords[(service_name, username)] = password

    def delete_password(self, service_name: str, username: str) -> None:
        try:
            del self.passwords[(service_name, username)]
        except KeyError as exc:
            raise PasswordDeleteError("password not found") from exc


@pytest.fixture(autouse=True)
def fake_keyring(monkeypatch: pytest.MonkeyPatch) -> FakeKeyring:
    store = FakeKeyring()
    monkeypatch.setattr("keyring.get_password", store.get_password)
    monkeypatch.setattr("keyring.set_password", store.set_password)
    monkeypatch.setattr("keyring.delete_password", store.delete_password)
    return store
