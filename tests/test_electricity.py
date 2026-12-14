import unittest
from datetime import date
from services.electricity import total_outage_minutes, ukrainian_duration, format_schedule

class ElectricityTests(unittest.TestCase):
    def test_queue_32_example(self):
        self.assertEqual(total_outage_minutes(['1:00—7:00', '19:00—24:00']), 660)
        self.assertEqual(ukrainian_duration(660), '11 годин без світла')

    def test_queue_51_example(self):
        self.assertEqual(total_outage_minutes(['6:50—13:30', '16:30-00:00']), 850)
        self.assertEqual(ukrainian_duration(850), '14 год 10 хв без світла')

    def test_schedule_header_update(self):
        text = format_schedule(date(2026, 12, 14), {'3.2': [], '5.1': None}, updated=True)
        self.assertTrue(text.startswith('💡 Оновлені графіки світла'))
        self.assertIn('Без відключень', text)
        self.assertIn('Графік ще не опубліковано', text)

if __name__ == '__main__':
    unittest.main()
