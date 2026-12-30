import json
import tempfile
import unittest
from pathlib import Path

import mailer
from cli import euros
from payments import CardGateway, Declined
from sales import BoxOffice
from validation import Refused, check_email, check_quantity


class PartsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        shows = {"gig": {"title": "Gig", "seats": 2, "price_cents": 1050}}
        (Path(self.tmp.name) / "shows.json").write_text(json.dumps(shows))
        self.office = BoxOffice(self.tmp.name)

    def tearDown(self):
        self.office.store.db.close()
        self.tmp.cleanup()

    def buy(self, token="tok_visa"):
        return self.office.buy("Ana", "ana@example.com", "gig", "1", token)

    def codes(self):
        return [r["code"] for r in self.office.store.db.execute("SELECT code FROM tickets")]

    def test_validation(self):
        self.assertEqual(check_quantity("6"), 6)
        for bad in ("0", "7", "-1", "two"):
            with self.assertRaises(Refused):
                check_quantity(bad)
        with self.assertRaises(Refused):
            check_email("nobody")

    def test_gateway(self):
        with self.assertRaises(Declined):
            CardGateway(Path(self.tmp.name) / "l").charge("tok_declined", 1)

    def test_text(self):
        self.assertIn("AB12", mailer.ticket_email("Ana", "Gig", ["AB12"]))
        self.assertEqual(euros(1050), "10.50 EUR")

    def test_sells_until_full(self):
        self.assertEqual(self.buy()[1], 1)
        self.assertEqual(self.buy()[1], 0)
        with self.assertRaises(Refused):
            self.buy()

    def test_declined_sells_nothing(self):
        with self.assertRaises(Refused):
            self.buy("tok_declined")
        self.assertEqual(self.office.seats_left("gig"), 2)
        self.assertFalse(self.office.outbox.exists())

    def test_door_once(self):
        self.buy()
        code = self.codes()[0]
        self.assertTrue(self.office.admit(code.lower()))
        self.assertFalse(self.office.admit(code))
        self.assertFalse(self.office.admit("NOPE"))

    def test_refund(self):
        order_id, _ = self.buy()
        self.assertEqual(self.office.refund(order_id), 1050)
        self.assertEqual(self.office.seats_left("gig"), 2)
        self.assertEqual(self.office.report(), [("Gig", 0, 0)])
        with self.assertRaises(Refused):
            self.office.refund(order_id)

    def test_no_refund_after_entry(self):
        order_id, _ = self.buy()
        self.office.admit(self.codes()[0])
        with self.assertRaises(Refused):
            self.office.refund(order_id)


if __name__ == "__main__":
    unittest.main()
