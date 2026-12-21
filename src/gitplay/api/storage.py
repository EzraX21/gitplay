from __future__ import annotations

import keyring
from keyring.errors import KeyringError, PasswordDeleteError

from gitplay.api.errors import AuthorizationError
from gitplay.api.models import StoredToken
from gitplay.api.settings import APP_NAME, KEYRING_ACCOUNT


def load_token() -> StoredToken | None:
    """Read the token from the system keyring, or ``None`` if absent.

    A corrupt entry is deleted rather than raising: the user can always sign in
    again, and a crash on startup would be worse.
    """
    try:
        raw = keyring.get_password(APP_NAME, KEYRING_ACCOUNT)
    except KeyringError as exc:
        raise AuthorizationError(f"无法读取系统钥匙串: {exc}") from exc
    if raw is None:
        return None
    try:
        return StoredToken.from_json(raw)
    except (ValueError, KeyError, TypeError):
        clear_token()
        return None


def save_token(token: StoredToken) -> None:
    """Persist the token in the system keyring."""
    try:
        keyring.set_password(APP_NAME, KEYRING_ACCOUNT, token.to_json())
    except KeyringError as exc:
        raise AuthorizationError(f"无法写入系统钥匙串: {exc}") from exc


def clear_token() -> None:
    """Delete the stored token; a missing entry is not an error."""
    try:
        keyring.delete_password(APP_NAME, KEYRING_ACCOUNT)
    except PasswordDeleteError:
        pass
    except KeyringError as exc:
        raise AuthorizationError(f"无法清除系统钥匙串: {exc}") from exc
