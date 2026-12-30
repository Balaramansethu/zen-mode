import sys
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))

import rules  # noqa: E402
import service  # noqa: E402
from main import handle  # noqa: E402
from store import Store  # noqa: E402


class RulesTest(unittest.TestCase):
    def test_week_starts_on_monday(self):
        self.assertEqual(rules.week_of(date(2026, 12, 27)), "2026-12-21")
        self.assertEqual(rules.week_of(date(2026, 12, 28)), "2026-12-28")

    def test_hours_limits(self):
        self.assertEqual(rules.parse_hours("7.5"), 750)
        self.assertEqual(rules.parse_hours("24"), 2400)
        for bad in ["", "-1", "24.5", "abc", "7,5", None]:
            with self.assertRaises(rules.Refused):
                rules.parse_hours(bad)

    def test_rate_must_be_positive(self):
        self.assertEqual(rules.parse_rate("15.50"), 1550)
        with self.assertRaises(rules.Refused):
            rules.parse_rate("0")

    def test_overtime_above_forty(self):
        self.assertEqual(rules.amount(4000, 1000), Decimal(40000))
        self.assertEqual(rules.amount(4500, 1000), Decimal(47500))


class ServiceTest(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")

    def tearDown(self):
        self.store.db.close()

    def save(self, day, hours, worker="w1"):
        return handle({"action": "save_hours", "worker": worker, "date": day, "hours": hours}, self.store)

    def test_saving_a_day_again_replaces_it(self):
        self.save("2026-12-21", "8")
        self.save("2026-12-21", "6")
        self.assertEqual([d["hundredths"] for d in self.store.week_hours("2026-12-21")], [600])

    def test_run_pays_each_person(self):
        self.save("2026-12-21", "8")
        self.save("2026-12-22", "8")
        self.save("2026-12-22", "5", "w2")
        answer = service.run_payroll(self.store, {"date": "2026-12-23"})
        self.assertEqual([p["pay_cents"] for p in answer["people"]], [23200, 8000])
        self.assertEqual(answer["total_cents"], 31200)

    def test_a_week_is_paid_once_and_then_locked(self):
        self.save("2026-12-21", "8")
        self.assertTrue(handle({"action": "run", "date": "2026-12-21"}, self.store)["ok"])
        self.assertFalse(handle({"action": "run", "date": "2026-12-24"}, self.store)["ok"])
        self.assertFalse(self.save("2026-12-22", "3")["ok"])

    def test_empty_week_is_not_marked_paid(self):
        self.assertFalse(handle({"action": "run", "date": "2026-12-21"}, self.store)["ok"])
        self.assertFalse(self.store.is_paid("2026-12-21"))

    def test_payslip_for_a_paid_week(self):
        self.save("2026-12-21", "7.5")
        ask = {"action": "payslip", "worker": "w1", "date": "2026-12-21"}
        self.assertFalse(handle(ask, self.store)["ok"])
        handle({"action": "run", "date": "2026-12-21"}, self.store)
        self.assertEqual(handle(ask, self.store)["pay_cents"], 10875)

    def test_change_rate(self):
        handle({"action": "change_rate", "worker": "w1", "rate": "20"}, self.store)
        self.assertEqual(self.store.worker("w1")["rate_cents"], 2000)


if __name__ == "__main__":
    unittest.main()
