from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


def parse_timestamp(value: str | None) -> datetime | None:
    if value is None:
        return None
    parsed = datetime.fromisoformat(value)
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def expiry_after(seconds: int | None) -> datetime | None:
    if seconds is None:
        return None
    return datetime.now(timezone.utc) + timedelta(seconds=int(seconds))


@dataclass(frozen=True)
class StoredToken:
    access_token: str
    refresh_token: str | None = None
    expires_at: datetime | None = None
    refresh_expires_at: datetime | None = None

    @property
    def expired(self) -> bool:
        return self.expires_at is not None and self.expires_at <= datetime.now(timezone.utc)

    @property
    def refreshable(self) -> bool:
        if self.refresh_token is None:
            return False
        return self.refresh_expires_at is None or self.refresh_expires_at > datetime.now(timezone.utc)

    def to_json(self) -> str:
        return json.dumps(
            {
                "access_token": self.access_token,
                "refresh_token": self.refresh_token,
                "expires_at": self.expires_at.isoformat() if self.expires_at else None,
                "refresh_expires_at": self.refresh_expires_at.isoformat() if self.refresh_expires_at else None,
            }
        )

    @classmethod
    def from_json(cls, raw: str) -> StoredToken:
        data = json.loads(raw)
        return cls(
            access_token=data["access_token"],
            refresh_token=data.get("refresh_token"),
            expires_at=parse_timestamp(data.get("expires_at")),
            refresh_expires_at=parse_timestamp(data.get("refresh_expires_at")),
        )


@dataclass(frozen=True)
class DeviceCode:
    device_code: str
    user_code: str
    verification_uri: str
    expires_at: datetime
    interval: int
