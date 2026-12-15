import unittest
from datetime import datetime, timezone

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


class AlertAdapterTests(unittest.TestCase):
    def test_active_air_raid_in_odesa_oblast(self):
        snapshot = normalize_provider_payload({"alerts": [alert()]}, now=NOW)
        self.assertEqual(snapshot.status, "active")
        self.assertEqual(snapshot.scope, "oblast")
        self.assertEqual(snapshot.active_count, 1)
        self.assertEqual(snapshot.region, "Одеська область")

    def test_empty_feed_is_clear_for_odesa_oblast(self):
        snapshot = normalize_provider_payload({"alerts": []}, now=NOW)
        self.assertEqual(snapshot.status, "clear")
        self.assertEqual(snapshot.scope, "oblast")
        self.assertEqual(snapshot.active_count, 0)

    def test_other_oblast_is_ignored(self):
        snapshot = normalize_provider_payload(
            {"alerts": [alert(oblast="Миколаївська область")]}, now=NOW
        )
        self.assertEqual(snapshot.status, "clear")

    def test_non_air_raid_threat_is_not_mislabeled_as_air_raid(self):
        snapshot = normalize_provider_payload(
            {"alerts": [alert(alert_type="artillery_shelling")]}, now=NOW
        )
        self.assertEqual(snapshot.status, "clear")

    def test_partial_alert_is_not_claimed_as_oblast_wide(self):
        snapshot = normalize_provider_payload(
            {"alerts": [alert(location_type="hromada")]}, now=NOW
        )
        self.assertEqual(snapshot.status, "active")
        self.assertEqual(snapshot.scope, "partial")

    def test_malformed_payload_never_becomes_clear(self):
        with self.assertRaises(AlertSourceError):
            normalize_provider_payload({}, now=NOW)

    def test_malformed_record_never_becomes_clear(self):
        with self.assertRaises(AlertSourceError):
            normalize_provider_payload({"alerts": ["bad-record"]}, now=NOW)


if __name__ == "__main__":
    unittest.main()
