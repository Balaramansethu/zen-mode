"""Appointments kept in a JSON file."""
import fcntl
import json
import os
import uuid
from contextlib import contextmanager
from pathlib import Path


class Store:
    """The appointment book. Cancelled appointments stay, flagged."""

    def __init__(self, path):
        """Take the path of the JSON file."""
        self.path = Path(path)

    def all(self):
        """Give every appointment as a list of dicts."""
        if not self.path.exists():
            return []
        return json.loads(self.path.read_text(encoding="utf-8"))

    @contextmanager
    def _locked(self):
        """Hold the file lock so the server and the reminder job never overwrite each other."""
        with open(self.path.with_suffix(".lock"), "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield

    def _write(self, items):
        """Take the full list and replace the file with it."""
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(temp, self.path)

    def add(self, name, phone, doctor, start):
        """Take patient, doctor and UTC start; save and give the new appointment."""
        item = {"id": uuid.uuid4().hex[:8], "name": name, "phone": phone, "doctor": doctor,
                "start": start.isoformat(), "cancelled": False, "reminded": False}
        with self._locked():
            self._write(self.all() + [item])
        return item

    def get(self, appointment_id):
        """Take an id and give the active appointment with it, or None."""
        return next((a for a in self.all()
                     if a["id"] == appointment_id and not a["cancelled"]), None)

    def is_taken(self, doctor, start):
        """Take a doctor and UTC start, say whether an active appointment holds it."""
        return any(a["doctor"] == doctor and a["start"] == start.isoformat() and not a["cancelled"]
                   for a in self.all())

    def update(self, appointment_id, **changes):
        """Take an id and field values and save them on that appointment."""
        with self._locked():
            items = self.all()
            for item in items:
                if item["id"] == appointment_id:
                    item.update(changes)
            self._write(items)
