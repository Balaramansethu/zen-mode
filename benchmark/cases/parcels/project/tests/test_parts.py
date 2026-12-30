import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

import reminders
from directory import Directory
from notifier import Notifier, arrival_text
from service import Desk
from store import Store
from validation import InputError, clean_code, clean_flat, clean_label

PEOPLE = [{"flat": "1A", "name": "Ana", "phone": "+1"}, {"flat": "2B", "name": "Ben", "phone": "+2"}]


class PartsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "r.json").write_text(json.dumps(PEOPLE))
        self.store = Store(self.dir / "p.db")
        self.directory = Directory(self.dir / "r.json")
        self.notifier = Notifier(self.directory, self.dir / "out.jsonl")
        self.desk = Desk(self.store, self.directory, self.notifier)
        self.day = date(2027, 3, 1)

    def tearDown(self):
        self.store.db.close()
        self.tmp.cleanup()

    def test_validation(self):
        self.assertEqual(clean_flat(" 1a "), "1A")
        self.assertEqual(clean_label("  Royal   Mail ", "courier"), "Royal Mail")
        self.assertEqual(clean_code(" 012345 "), "012345")
        with self.assertRaises(InputError):
            clean_code("12ab")

    def test_contact(self):
        self.assertEqual(self.directory.contact_for("2B")["name"], "Ben")
        self.assertIsNone(self.directory.contact_for("9Z"))

    def test_send_writes_outbox(self):
        self.assertEqual(self.notifier.send("1A", arrival_text("DHL", "A1", "123456")), "+1")
        self.assertIn("123456", (self.dir / "out.jsonl").read_text())

    def test_log_and_pick_up_once(self):
        _, code = self.desk.log_parcel("1a", "DHL", "a1", self.day)
        with self.assertRaises(InputError):
            self.desk.pick_up("2B", code)
        self.assertEqual(self.desk.pick_up("1A", code)["shelf"], "A1")
        with self.assertRaises(InputError):
            self.desk.pick_up("1A", code)
        self.assertEqual(self.store.waiting(), [])

    def test_unknown_flat(self):
        with self.assertRaises(InputError):
            self.desk.log_parcel("9Z", "DHL", "A1", self.day)

    def test_send_back(self):
        parcel_id, _ = self.desk.log_parcel("1A", "DHL", "A1", self.day)
        self.desk.send_back(parcel_id)
        self.assertEqual(self.store.on_file(), [])

    def test_reminder_after_three_days_once_a_day(self):
        self.desk.log_parcel("1A", "DHL", "A1", self.day)
        self.assertEqual(reminders.run(self.store, self.notifier, date(2027, 3, 3)), 0)
        self.assertEqual(reminders.run(self.store, self.notifier, date(2027, 3, 4)), 1)
        self.assertEqual(reminders.run(self.store, self.notifier, date(2027, 3, 4)), 0)


if __name__ == "__main__":
    unittest.main()
