import json
import tempfile
import unittest
from datetime import date, datetime, timezone
from pathlib import Path

import clock
import messages
import reminders
import server
from service import Clinic
from validation import Invalid, check_phone, check_slot

NOW = datetime(2027, 1, 4, 8, 0, tzinfo=timezone.utc)


class PartsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        (Path(self.tmp.name) / "doctors.json").write_text(json.dumps({"lee": "Dr. Lee"}))
        self.clinic = Clinic(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def book(self, time="2027-01-12T09:00"):
        body = {"name": "Ana", "phone": "+34 600 000 001", "doctor": "lee", "time": time}
        return server.handle_post(self.clinic, "/book", body, NOW)

    def test_clock(self):
        utc = clock.to_utc(datetime(2027, 1, 12, 9, 0))
        self.assertEqual(utc.hour, 8)
        self.assertEqual(clock.to_local(utc).hour, 9)
        self.assertEqual(clock.pretty(datetime(2027, 1, 12, 9, 0)), "Tuesday 12 January at 09:00")

    def test_validation(self):
        self.assertEqual(check_phone({"phone": "600-000-001"}), "600000001")
        for bad in ("2027-01-16T09:00", "2027-01-12T17:00", "2027-01-12T09:15", "2026-01-12T09:00"):
            with self.assertRaises(Invalid):
                check_slot({"time": bad}, NOW)

    def test_message(self):
        text = messages.reminder("Ana", "Dr. Lee", datetime(2027, 1, 12, 9, 0))
        self.assertIn("at 09:00", text)

    def test_no_double_booking(self):
        self.assertEqual(self.book()[0], 201)
        self.assertEqual(self.book()[0], 409)

    def test_cancel_frees_slot(self):
        _, reply = self.book()
        self.clinic.cancel(reply["id"])
        self.assertEqual(self.book()[0], 201)

    def test_move(self):
        _, reply = self.book()
        self.clinic.move(reply["id"], datetime(2027, 1, 12, 10, 30))
        self.assertEqual([r[0] for r in self.clinic.day_list("lee", date(2027, 1, 12))], ["10:30"])

    def test_reminder_once(self):
        self.book()
        evening = datetime(2027, 1, 11, 17, 0, tzinfo=timezone.utc)
        self.assertEqual(reminders.run(self.clinic, evening), 1)
        self.assertEqual(reminders.run(self.clinic, evening), 0)


if __name__ == "__main__":
    unittest.main()
