from __future__ import annotations

import os

from gitplay.api.errors import AuthorizationError

CLIENT_ID_ENV = "GITPLAY_GITHUB_CLIENT_ID"
DEFAULT_CLIENT_ID = "Iv23liRuq3rpFyM0mAVh"

APP_NAME = "gitplay"
KEYRING_ACCOUNT = "github-user-token"

DEVICE_CODE_URL = "https://github.com/login/device/code"
ACCESS_TOKEN_URL = "https://github.com/login/oauth/access_token"
DEVICE_GRANT_TYPE = "urn:ietf:params:oauth:grant-type:device_code"
REFRESH_GRANT_TYPE = "refresh_token"
OFFLINE_SCOPE = "offline_access"

REQUEST_TIMEOUT = 15
DEFAULT_DEVICE_LIFETIME = 900
DEFAULT_POLL_INTERVAL = 5


def client_id() -> str:
    """The GitHub App client id: env var first, then the baked-in default.

    Device flow has no client secret, so the id is not sensitive; it still can
    be overridden so one checkout can talk to a different App.
    """
    value = os.environ.get(CLIENT_ID_ENV, "").strip() or DEFAULT_CLIENT_ID.strip()
    if not value:
        raise AuthorizationError(
            f"GitHub App client id is not set. Export {CLIENT_ID_ENV}=<client id> "
            "or fill DEFAULT_CLIENT_ID in gitplay/api/settings.py."
        )
    return value
