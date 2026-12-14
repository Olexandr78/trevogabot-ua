import unittest
from datetime import datetime, timezone

from services.alerts import AlertSourceError, normalize_provider_payload


NOW = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)


class AlertAdapterTests(unittest.TestCase):
    def test_empty_valid_feed_is_clear_for_odesa_oblast(self):
        snapshot = normalize_provider_payload({"alerts": []}, now=NOW)
        self.assertEqual(snapshot.status, "clear")
        self.assertEqual(snapshot.scope, "oblast")
        self.assertEqual(snapshot.active_count, 0)
        self.assertEqual(snapshot.region, "Одеська область")

    def test_oblast_alert_is_not_claimed_as_pivdenne_only(self):
        snapshot = normalize_provider_payload(
            {"alerts": [{
                "location_oblast": "Одеська область",
                "location_type": "oblast",
                "updated_at": "2026-12-14T11:58:00Z",
                "started_at": "2026-12-14T11:40:00Z",
            }]},
            now=NOW,
        )
        self.assertEqual(snapshot.status, "active")
        self.assertEqual(snapshot.scope, "oblast")
        self.assertEqual(snapshot.source_timestamp, datetime(2026, 12, 14, 11, 58, tzinfo=timezone.utc))

    def test_partial_area_alert_is_marked_partial(self):
        snapshot = normalize_provider_payload(
            {"alerts": [{
                "location_oblast": "Одеська область",
                "location_title": "Одеський район",
                "location_type": "raion",
                "updated_at": "2026-12-14T11:58:00Z",
            }]},
            now=NOW,
        )
        self.assertEqual(snapshot.status, "active")
        self.assertEqual(snapshot.scope, "partial")

    def test_malformed_payload_never_becomes_clear(self):
        with self.assertRaises(AlertSourceError):
            normalize_provider_payload({}, now=NOW)

    def test_unrelated_oblast_is_ignored(self):
        snapshot = normalize_provider_payload(
            {"alerts": [{"location_oblast": "Миколаївська область", "location_type": "oblast"}]},
            now=NOW,
        )
        self.assertEqual(snapshot.status, "clear")


if __name__ == "__main__":
    unittest.main()
