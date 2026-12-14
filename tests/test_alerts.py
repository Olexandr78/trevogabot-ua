from datetime import datetime, timezone

import pytest

from services.alerts import AlertSourceError, normalize_provider_payload


NOW = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)


def test_empty_valid_feed_is_clear_for_odesa_oblast():
    snapshot = normalize_provider_payload({"alerts": []}, now=NOW)
    assert snapshot.status == "clear"
    assert snapshot.scope == "oblast"
    assert snapshot.active_count == 0
    assert snapshot.region == "Одеська область"


def test_oblast_alert_is_not_claimed_as_pivdenne_only():
    snapshot = normalize_provider_payload(
        {"alerts": [{
            "location_oblast": "Одеська область",
            "location_type": "oblast",
            "updated_at": "2026-12-14T11:58:00Z",
            "started_at": "2026-12-14T11:40:00Z",
        }]},
        now=NOW,
    )
    assert snapshot.status == "active"
    assert snapshot.scope == "oblast"
    assert snapshot.source_timestamp == datetime(2026, 12, 14, 11, 58, tzinfo=timezone.utc)


def test_partial_area_alert_is_marked_partial():
    snapshot = normalize_provider_payload(
        {"alerts": [{
            "location_oblast": "Одеська область",
            "location_title": "Одеський район",
            "location_type": "raion",
            "updated_at": "2026-12-14T11:58:00Z",
        }]},
        now=NOW,
    )
    assert snapshot.status == "active"
    assert snapshot.scope == "partial"


def test_malformed_payload_never_becomes_clear():
    with pytest.raises(AlertSourceError):
        normalize_provider_payload({}, now=NOW)


def test_unrelated_oblast_is_ignored():
    snapshot = normalize_provider_payload(
        {"alerts": [{"location_oblast": "Миколаївська область", "location_type": "oblast"}]},
        now=NOW,
    )
    assert snapshot.status == "clear"
