import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))

import rules  # noqa: E402
from main import handle  # noqa: E402
from report import charge  # noqa: E402
from store import Store  # noqa: E402


class RulesTest(unittest.TestCase):
    def test_month_before(self):
        self.assertEqual(rules.month_before("2027-01"), "2026-12")
        self.assertEqual(rules.month_before("2026-10"), "2026-09")

    def test_reading(self):
        self.assertEqual(rules.parse_reading("128.4"), 128400)
        for bad in ["", "-1", "1,5", "abc", "1.2345", None]:
            with self.assertRaises(rules.Refused):
                rules.parse_reading(bad)

    def test_charge(self):
        self.assertEqual(charge(8400), 2100)
        self.assertEqual(charge(2), 1)


class ServerTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store = Store(Path(folder.name) / "readings.json")

    def send(self, flat, month, reading, note=""):
        body = {"action": "reading", "flat": flat, "month": month, "reading": reading, "note": note}
        return handle(body, self.store)

    def test_reading_must_fit_between_neighbours(self):
        self.assertFalse(self.send("1A", "2026-12", "100")["ok"])
        self.assertFalse(self.send("1A", "2026-10", "200")["ok"])
        self.assertTrue(self.send("1A", "2026-12", "128.4")["ok"])

    def test_same_month_is_replaced(self):
        self.send("1A", "2026-12", "140")
        self.assertIn("Corrected", self.send("1A", "2026-12", "135")["message"])
        self.assertEqual(self.store.readings()["1A"]["2026-12"]["litres"], 135000)

    def test_report(self):
        answer = handle({"action": "report", "month": "2026-11"}, self.store)
        self.assertEqual([x["charge_cents"] for x in answer["lines"]], [2100, 1438, None, 2188])
        self.assertEqual(answer["total_cents"], 5726)
        self.assertEqual(answer["missing_count"], 1)
        self.assertFalse(self.store.path.exists())


if __name__ == "__main__":
    unittest.main()
