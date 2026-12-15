"""Alerts.in.ua integration with explicit oblast-level scope and fail-closed parsing."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import aiohttp

API_URL = "https://api.alerts.in.ua/v1/alerts/active.json"
ODESA_OBLAST = "Одеська область"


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

    @property
    def is_fresh(self) -> bool:
        age = (datetime.now(timezone.utc) - self.received_timestamp).total_seconds()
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
    """Normalize a successful /v1/alerts/active.json response for Odesa Oblast.

    The provider's active-alert feed is authoritative only for its documented
    administrative location fields. This adapter never claims a Pivdenne-only status.
    An empty, valid alerts list means no active alert records for Odesa Oblast at fetch
    time; malformed or missing data raises instead of becoming an all-clear.
    """
    if not isinstance(payload, dict) or not isinstance(payload.get("alerts"), list):
        raise AlertSourceError("Provider response has no valid 'alerts' list")

    matching: list[dict[str, Any]] = []
    for item in payload["alerts"]:
        if not isinstance(item, dict):
            raise AlertSourceError("Provider returned a malformed alert record")
        oblast = item.get("location_oblast")
        title = item.get("location_title")
        alert_type = item.get("alert_type")
        if (oblast == ODESA_OBLAST or title == ODESA_OBLAST) and alert_type == "air_raid":
            matching.append(item)

    received = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    timestamps = [
        stamp
        for item in matching
        for stamp in (_parse_timestamp(item.get("updated_at")), _parse_timestamp(item.get("started_at")))
        if stamp is not None
    ]
    source_time = max(timestamps) if timestamps else received

    if matching:
        # The active-alert feed can contain oblast, raion, or hromada records.
        # Do not present these as a Pivdenne-specific warning.
        broad = any(item.get("location_type") == "oblast" for item in matching)
        scope = "oblast" if broad else "partial"
        status = "active"
    else:
        scope = "oblast"
        status = "clear"

    return AlertSnapshot(
        region=ODESA_OBLAST,
        status=status,
        scope=scope,
        source_timestamp=source_time,
        received_timestamp=received,
        active_count=len(matching),
    )


async def fetch_odessa_snapshot(token: str, *, timeout_seconds: int = 15) -> AlertSnapshot:
    if not token.strip():
        raise AlertSourceError("ALERTS_API_TOKEN is not configured")
    timeout = aiohttp.ClientTimeout(total=timeout_seconds)
    headers = {"Authorization": f"Bearer {token.strip()}", "Accept": "application/json"}
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(API_URL, headers=headers) as response:
                if response.status != 200:
                    raise AlertSourceError(f"Alerts.in.ua returned HTTP {response.status}")
                payload = await response.json(content_type=None)
    except AlertSourceError:
        raise
    except (aiohttp.ClientError, TimeoutError, ValueError) as exc:
        raise AlertSourceError(f"Alerts.in.ua request failed: {type(exc).__name__}") from exc
    return normalize_provider_payload(payload)
