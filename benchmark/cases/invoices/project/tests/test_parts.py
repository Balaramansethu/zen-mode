import json
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

import render
from billing import Books
from validation import Refused, parse_date, parse_hours, parse_month, parse_number


class PartsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        clients = {"a": {"name": "A & Co", "email": "a@x.example", "rate": "33.33"}}
        (Path(self.tmp.name) / "clients.json").write_text(json.dumps(clients))
        self.books = Books(self.tmp.name)
        self.day = date(2027, 2, 1)

    def tearDown(self):
        self.books.store.db.close()
        self.tmp.cleanup()

    def test_validation(self):
        self.assertEqual(parse_hours("1.25"), Decimal("1.25"))
        self.assertEqual(parse_month("2027-02"), (2027, 2))
        self.assertEqual(parse_number("inv-0012"), 12)
        for check, bad in ((parse_hours, "0"), (parse_hours, "nan"), (parse_hours, "25"),
                           (parse_date, "2027-02-30"), (parse_month, "2027-13")):
            with self.assertRaises(Refused):
                check(bad)

    def test_rounding(self):
        self.assertEqual(render.line_cents(Decimal("0.5"), Decimal("33.33")), 1667)
        self.assertEqual(render.euros(1205), "12.05 EUR")

    def test_invoice_once(self):
        self.books.note("a", "2027-01-31", "0.5", "x")
        self.books.note("a", "2027-02-01", "1", "next month")
        self.assertEqual(self.books.make_invoices("2027-01", self.day),
                         [("INV-0001", "A & Co", 1667)])
        self.assertEqual(self.books.make_invoices("2027-01", self.day), [])

    def test_pay_and_remind(self):
        self.books.note("a", "2027-01-05", "1", "x")
        self.books.make_invoices("2027-01", self.day)
        self.assertEqual(self.books.remind(date(2027, 2, 15)), [])
        self.assertEqual(self.books.remind(date(2027, 2, 16)), ["INV-0001"])
        self.assertEqual(self.books.remind(date(2027, 2, 22)), [])
        self.books.pay("INV-0001", date(2027, 2, 22))
        self.assertEqual(self.books.remind(date(2027, 3, 30)), [])
        with self.assertRaises(Refused):
            self.books.pay("INV-0001", self.day)


if __name__ == "__main__":
    unittest.main()
