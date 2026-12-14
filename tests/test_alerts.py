import unittest
from datetime import datetime, timezone

from services.alerts import AlertSourceError, normalize_provider_payload


NOW = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)


class AlertAdapterTests(unittest.TestCase):
    def payload(self, alert=False):
        return {
            "state": {
                "id": 15,
                "name": "Одеська область",
                "name_en": "Odesa oblast",
                "alert": alert,
                "changed": "2026-12-14T11:58:00+02:00",
            },
            "last_update": "2026-12-14T11:59:30+02:00",
        }

    def test_active_oblast_alert(self):
        snapshot = normalize_provider_payload(self.payload(True), now=NOW)
        self.assertEqual(snapshot.status, "active")
        self.assertEqual(snapshot.scope, "oblast")
        self.assertEqual(snapshot.region, "Одеська область")
        self.assertEqual(snapshot.active_count, 1)
        self.assertEqual(snapshot.source_timestamp, datetime(2026, 12, 14, 9, 58, tzinfo=timezone.utc))

    def test_no_active_alert(self):
        snapshot = normalize_provider_payload(self.payload(False), now=NOW)
        self.assertEqual(snapshot.status, "clear")
        self.assertEqual(snapshot.active_count, 0)

    def test_unexpected_region_is_rejected(self):
        payload = self.payload()
        payload["state"]["id"] = 14
        with self.assertRaises(AlertSourceError):
            normalize_provider_payload(payload, now=NOW)

    def test_missing_timestamp_is_rejected(self):
        payload = self.payload()
        del payload["last_update"]
        with self.assertRaises(AlertSourceError):
            normalize_provider_payload(payload, now=NOW)

    def test_invalid_status_is_rejected(self):
        payload = self.payload()
        payload["state"]["alert"] = "false"
        with self.assertRaises(AlertSourceError):
            normalize_provider_payload(payload, now=NOW)

    def test_wrong_payload_is_rejected(self):
        with self.assertRaises(AlertSourceError):
            normalize_provider_payload({"alerts": []}, now=NOW)


if __name__ == "__main__":
    unittest.main()
