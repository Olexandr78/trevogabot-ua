from dataclasses import dataclass
from datetime import datetime, timezone

@dataclass(frozen=True)
class AlertSnapshot:
    region: str
    status: str
    source_timestamp: datetime
    received_timestamp: datetime

    @property
    def is_fresh(self) -> bool:
        age = (datetime.now(timezone.utc) - self.received_timestamp).total_seconds()
        return 0 <= age <= 300


def normalize_provider_payload(payload: dict) -> AlertSnapshot:
    """Provider-specific mapping must be implemented against current official API docs.

    Do not guess locality-level status from an oblast-wide status. Do not map missing,
    stale, malformed, or unavailable data to 'all clear'.
    """
    raise NotImplementedError('Configure a documented alert provider adapter before enabling automatic alert posts.')
