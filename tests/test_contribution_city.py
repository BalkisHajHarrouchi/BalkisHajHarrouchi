import json
import sys
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import contribution_city as city

class FakeResponse:
    def __init__(self, data):
        self.data = json.dumps(data).encode()
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def read(self):
        return self.data

class ContributionCityTests(unittest.TestCase):
    def test_all_calendar_alignments_and_zero_counts(self):
        for offset in range(7):
            start = date(2026, 1, 4) + timedelta(days=offset)
            values = {start + timedelta(days=i): 0 for i in range(365)}
            with self.subTest(offset=offset):
                ET.fromstring(city.render(values))
                values[start] = 1
                values[max(values)] = 1000
                ET.fromstring(city.render(values))

    def test_demo_is_visibly_labeled(self):
        image = city.render(city.demo_days(), demo=True)
        self.assertIn("DEMO · ILLUSTRATIVE DATA", image)
        self.assertIn("Illustrative only.", image)
        self.assertNotIn("DEMO", city.render(city.demo_days()))

    def test_pending_has_no_statistics(self):
        image = city.pending()
        ET.fromstring(image)
        self.assertIn("NO ACTIVITY DATA PUBLISHED YET", image)

    def test_api_complete_calendar(self):
        start = datetime.now(timezone.utc).date() - timedelta(days=364)
        days = [{"date":(start+timedelta(days=i)).isoformat(),"contributionCount": i%3} for i in range(365)]
        payload = {"data":{"user":{"contributionsCollection":{"contributionCalendar":{"weeks":[{"contributionDays": days}]}}}}}
        with patch.object(city, "urlopen", return_value=FakeResponse(payload)):
            values = city.fetch("example", "test")
        self.assertEqual(len(values),365)
        self.assertEqual(values[start],0)

    def test_incomplete_calendar_is_rejected(self):
        payload = {"data":{"user":{"contributionsCollection":{"contributionCalendar":{"weeks":[]}}}}}
        with patch.object(city, "urlopen", return_value=FakeResponse(payload)):
            with self.assertRaisesRegex(RuntimeError, "complete"):
                city.fetch("example", "test")

    def test_api_error_is_rejected(self):
        with patch.object(city, "urlopen", return_value=FakeResponse({"errors":[{"message":"Denied"}]})):
            with self.assertRaisesRegex(RuntimeError, "GraphQL"):
                city.fetch("example","test")

if __name__ == "__main__":
    unittest.main()
