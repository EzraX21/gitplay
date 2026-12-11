from __future__ import annotations

import time
import webbrowser
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime
from typing import Any

import requests

from gitplay.api import settings, storage
from gitplay.api.errors import AuthorizationError
from gitplay.api.models import DeviceCode, StoredToken, expiry_after


def post_form(url: str, payload: dict[str, str]) -> dict[str, Any]:
    try:
        response = requests.post(
            url,
            data=payload,
            headers={"Accept": "application/json"},
            timeout=settings.REQUEST_TIMEOUT,
        )
    except requests.RequestException as exc:
        raise AuthorizationError(f"请求 {url} 失败: {exc}") from exc
    if response.status_code != 200:
        raise AuthorizationError(f"{url} 返回 HTTP {response.status_code}: {response.text[:200]}")
    try:
        body = response.json()
    except ValueError as exc:
        raise AuthorizationError(f"{url} 未返回 JSON: {response.text[:200]}") from exc
    if not isinstance(body, dict):
        raise AuthorizationError(f"{url} 返回了非对象响应: {body!r}")
    return body


def token_from_payload(payload: dict[str, Any]) -> StoredToken:
    return StoredToken(
        access_token=payload["access_token"],
        refresh_token=payload.get("refresh_token"),
        expires_at=expiry_after(payload.get("expires_in")),
        refresh_expires_at=expiry_after(payload.get("refresh_token_expires_in")),
    )


def request_device_code() -> DeviceCode:
    payload = post_form(
        settings.DEVICE_CODE_URL,
        {"client_id": settings.client_id(), "scope": settings.OFFLINE_SCOPE},
    )
    missing = [
        field for field in ("device_code", "user_code", "verification_uri") if field not in payload
    ]
    if missing:
        raise AuthorizationError(f"申请设备码失败，缺少字段 {missing}: {payload}")
    return DeviceCode(
        device_code=payload["device_code"],
        user_code=payload["user_code"],
        verification_uri=payload["verification_uri"],
        expires_at=expiry_after(payload.get("expires_in", settings.DEFAULT_DEVICE_LIFETIME)),
        interval=int(payload.get("interval", settings.DEFAULT_POLL_INTERVAL)),
    )


def poll_for_token(
    code: DeviceCode,
    on_code: Callable[[DeviceCode], None] | None = None,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    should_stop: Callable[[], bool] = lambda: False,
) -> StoredToken:
    if on_code is None:
        on_code = _prompt_code
    on_code(code)

    while clock() < code.expires_at:
        sleep(code.interval)
        if should_stop():
            raise AuthorizationError("登录已取消")
        payload = post_form(
            settings.ACCESS_TOKEN_URL,
            {
                "client_id": settings.client_id(),
                "device_code": code.device_code,
                "grant_type": settings.DEVICE_GRANT_TYPE,
            },
        )
        if "access_token" in payload:
            return token_from_payload(payload)

        error = payload.get("error")
        if error == "authorization_pending":
            continue
        if error == "slow_down":
            code = replace(code, interval=int(payload.get("interval", code.interval + 5)))
            continue
        if error == "expired_token":
            raise AuthorizationError("设备码已过期，请重新登录")
        if error == "access_denied":
            raise AuthorizationError("用户拒绝了授权")
        if error == "device_flow_disabled":
            raise AuthorizationError(
                "该 GitHub App 未启用 Device Flow，请在 App 设置中勾选 Enable Device Flow"
            )
        raise AuthorizationError(
            f"授权失败: {payload.get('error_description') or error or payload}"
        )
    raise AuthorizationError("设备码已过期，请重新登录")


def refresh(stored: StoredToken) -> StoredToken:
    if stored.refresh_token is None:
        raise AuthorizationError("没有可用的 refresh token")
    # Device-flow refresh tokens reject a client_secret; sending one returns an auth error.
    payload = post_form(
        settings.ACCESS_TOKEN_URL,
        {
            "client_id": settings.client_id(),
            "grant_type": settings.REFRESH_GRANT_TYPE,
            "refresh_token": stored.refresh_token,
        },
    )
    if "access_token" not in payload:
        raise AuthorizationError(f"刷新令牌失败: {payload.get('error_description') or payload}")
    return token_from_payload(payload)


def _prompt_code(code: DeviceCode) -> None:
    print(f"请在浏览器打开 {code.verification_uri}")
    print(f"输入验证码 {code.user_code}")
    webbrowser.open(code.verification_uri)


def resolve_token(
    on_code: Callable[[DeviceCode], None] | None = None,
    should_stop: Callable[[], bool] = lambda: False,
) -> StoredToken:
    stored = storage.load_token()
    if stored is not None and not stored.expired:
        return stored
    if stored is not None and stored.refreshable:
        try:
            refreshed = refresh(stored)
        except AuthorizationError:
            storage.clear_token()
        else:
            storage.save_token(refreshed)
            return refreshed

    storage.clear_token()
    issued = poll_for_token(request_device_code(), on_code=on_code, should_stop=should_stop)
    storage.save_token(issued)
    return issued


def logout() -> None:
    storage.clear_token()
