from datetime import datetime, timezone

import pytest

from services.alerts import AlertSourceError, normalize_provider_payload


NOW = datetime(2026, 12, 15, 8, 0, tzinfo=timezone.utc)


def alert(*, oblast="Одеська область", alert_type="air_raid", location_type="oblast"):
    return {
        "location_oblast": oblast,
        "location_title": oblast,
        "location_type": location_type,
        "alert_type": alert_type,
        "updated_at": "2026-12-15T07:58:00Z",
        "started_at": "2026-12-15T07:40:00Z",
    }


def test_active_air_raid_in_odesa_oblast():
    snapshot = normalize_provider_payload({"alerts": [alert()]}, now=NOW)
    assert snapshot.status == "active"
    assert snapshot.scope == "oblast"
    assert snapshot.active_count == 1
    assert snapshot.region == "Одеська область"


def test_empty_feed_is_clear_for_odesa_oblast():
    snapshot = normalize_provider_payload({"alerts": []}, now=NOW)
    assert snapshot.status == "clear"
    assert snapshot.scope == "oblast"
    assert snapshot.active_count == 0


def test_other_oblast_is_ignored():
    snapshot = normalize_provider_payload(
        {"alerts": [alert(oblast="Миколаївська область")]}, now=NOW
    )
    assert snapshot.status == "clear"


def test_non_air_raid_threat_is_not_mislabeled_as_air_raid():
    snapshot = normalize_provider_payload(
        {"alerts": [alert(alert_type="artillery_shelling")]}, now=NOW
    )
    assert snapshot.status == "clear"


def test_partial_alert_is_not_claimed_as_oblast_wide():
    snapshot = normalize_provider_payload(
        {"alerts": [alert(location_type="hromada")]}, now=NOW
    )
    assert snapshot.status == "active"
    assert snapshot.scope == "partial"


def test_malformed_payload_never_becomes_clear():
    with pytest.raises(AlertSourceError):
        normalize_provider_payload({}, now=NOW)


def test_malformed_record_never_becomes_clear():
    with pytest.raises(AlertSourceError):
        normalize_provider_payload({"alerts": ["bad-record"]}, now=NOW)
