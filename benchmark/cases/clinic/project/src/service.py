"""Booking, cancelling, moving and the day list."""
import json
from datetime import datetime
from pathlib import Path

import clock
import messages
from store import Store
from validation import Invalid


class SlotTaken(Exception):
    """Another patient already has that doctor and time."""


class Clinic:
    """The appointment rules of the clinic."""

    def __init__(self, data_dir):
        """Take the data folder."""
        data = Path(data_dir)
        self.store = Store(data / "appointments.json")
        self.outbox = data / "outbox.jsonl"
        self.doctors = json.loads((data / "doctors.json").read_text(encoding="utf-8"))

    def book(self, name, phone, doctor, local_start):
        """Take patient, doctor key and local start; book, text the patient, give the record."""
        if doctor not in self.doctors:
            raise Invalid("We do not have that doctor.")
        start = clock.to_utc(local_start)
        if self.store.is_taken(doctor, start):
            raise SlotTaken()
        item = self.store.add(name, phone, doctor, start)
        text = messages.confirmation(name, self.doctors[doctor], local_start)
        messages.send(self.outbox, phone, text)
        return item

    def cancel(self, appointment_id):
        """Take an id, cancel that appointment and give the record as it was."""
        item = self.store.get(appointment_id)
        if item is None:
            raise Invalid("There is no such appointment.")
        self.store.update(appointment_id, cancelled=True)
        return item

    def move(self, appointment_id, local_start):
        """Take an id and a new local start; cancel the old one and book the new time."""
        old = self.cancel(appointment_id)
        return self.book(old["name"], old["phone"], old["doctor"], local_start)

    def day_list(self, doctor, day):
        """Take a doctor key and a date, give (local 'HH:MM', name, phone) in time order."""
        rows = []
        for item in self.store.all():
            local = clock.to_local(datetime.fromisoformat(item["start"]))
            if item["doctor"] == doctor and local.date() == day and not item["cancelled"]:
                rows.append((f"{local:%H:%M}", item["name"], item["phone"]))
        return sorted(rows)
