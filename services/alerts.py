"""alerts.com.ua integration for oblast-level air-alert status."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import aiohttp

API_URL = "https://alerts.com.ua/api/states/15"
ODESA_OBLAST = "Одеська область"
ODESA_STATE_ID = 15


class AlertSourceError(RuntimeError):
    """Raised when the provider cannot deliver a trustworthy snapshot."""


@dataclass(frozen=True)
class AlertSnapshot:
    region: str
    status: str
    scope: str
    source_timestamp: datetime
    received_timestamp: datetime
    active_count: int
    provider_timestamp: datetime

    @property
    def is_fresh(self) -> bool:
        age = (datetime.now(timezone.utc) - self.provider_timestamp).total_seconds()
        return 0 <= age <= 300

    @property
    def state_key(self) -> str:
        return f"{self.status}:{self.scope}:{self.active_count}"


def _parse_timestamp(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except ValueError:
        return None


def normalize_provider_payload(payload: dict[str, Any], *, now: datetime | None = None) -> AlertSnapshot:
    """Validate alerts.com.ua's /api/states/15 response.

    The provider documents state IDs for oblasts only. Odesa Oblast is ID 15.
    This adapter does not infer a separate Pivdenne status.
    """
    if not isinstance(payload, dict):
        raise AlertSourceError("Provider response is not a JSON object")
    state = payload.get("state")
    if not isinstance(state, dict):
        raise AlertSourceError("Provider response has no valid 'state' object")
    if state.get("id") != ODESA_STATE_ID or state.get("name") != ODESA_OBLAST:
        raise AlertSourceError("Provider returned an unexpected region")
    if not isinstance(state.get("alert"), bool):
        raise AlertSourceError("Provider returned an invalid alert status")

    provider_time = _parse_timestamp(payload.get("last_update"))
    changed_time = _parse_timestamp(state.get("changed"))
    if provider_time is None or changed_time is None:
        raise AlertSourceError("Provider response is missing valid timestamps")
    received = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)

    return AlertSnapshot(
        region=ODESA_OBLAST,
        status="active" if state["alert"] else "clear",
        scope="oblast",
        source_timestamp=changed_time,
        received_timestamp=received,
        active_count=1 if state["alert"] else 0,
        provider_timestamp=provider_time,
    )


async def fetch_odessa_snapshot(api_key: str, *, timeout_seconds: int = 15) -> AlertSnapshot:
    if not api_key.strip():
        raise AlertSourceError("ALERTS_COM_UA_API_KEY is not configured")
    timeout = aiohttp.ClientTimeout(total=timeout_seconds)
    headers = {"X-API-Key": api_key.strip(), "Accept": "application/json"}
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(API_URL, headers=headers) as response:
                if response.status != 200:
                    raise AlertSourceError(f"alerts.com.ua returned HTTP {response.status}")
                payload = await response.json(content_type=None)
    except AlertSourceError:
        raise
    except (aiohttp.ClientError, TimeoutError, ValueError) as exc:
        raise AlertSourceError(f"alerts.com.ua request failed: {type(exc).__name__}") from exc
    return normalize_provider_payload(payload)
