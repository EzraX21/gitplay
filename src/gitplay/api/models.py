from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


def parse_timestamp(value: str | None) -> datetime | None:
    """Parse an ISO timestamp; naive values are taken as UTC."""
    if value is None:
        return None
    parsed = datetime.fromisoformat(value)
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


def expiry_after(seconds: int | None) -> datetime | None:
    """An absolute expiry from GitHub's relative ``expires_in`` seconds."""
    if seconds is None:
        return None
    return datetime.now(UTC) + timedelta(seconds=int(seconds))


@dataclass(frozen=True)
class StoredToken:
    """An access token plus what is needed to decide whether to refresh it."""

    access_token: str
    refresh_token: str | None = None
    expires_at: datetime | None = None
    refresh_expires_at: datetime | None = None

    @property
    def expired(self) -> bool:
        """Whether the access token is past its expiry (no expiry = never)."""
        return self.expires_at is not None and self.expires_at <= datetime.now(UTC)

    @property
    def refreshable(self) -> bool:
        """Whether a refresh token exists and has not expired itself."""
        if self.refresh_token is None:
            return False
        return self.refresh_expires_at is None or self.refresh_expires_at > datetime.now(UTC)

    def to_json(self) -> str:
        """Serialise for the keyring; timestamps keep their timezone."""
        return json.dumps(
            {
                "access_token": self.access_token,
                "refresh_token": self.refresh_token,
                "expires_at": self.expires_at.isoformat() if self.expires_at else None,
                "refresh_expires_at": self.refresh_expires_at.isoformat()
                if self.refresh_expires_at
                else None,
            }
        )

    @classmethod
    def from_json(cls, raw: str) -> StoredToken:
        """Inverse of :meth:`to_json`; raises ``KeyError``/``ValueError`` on junk."""
        data = json.loads(raw)
        return cls(
            access_token=data["access_token"],
            refresh_token=data.get("refresh_token"),
            expires_at=parse_timestamp(data.get("expires_at")),
            refresh_expires_at=parse_timestamp(data.get("refresh_expires_at")),
        )


@dataclass(frozen=True)
class DeviceCode:
    """What GitHub returns when a device flow starts."""

    device_code: str
    user_code: str
    verification_uri: str
    expires_at: datetime
    interval: int
