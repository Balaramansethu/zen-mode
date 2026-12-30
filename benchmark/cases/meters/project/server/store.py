"""The readings file: {flat id: {month: {"litres": int, "note": str}}}."""
import json
import os
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


class Store:
    def __init__(self, path):
        """Takes the path of the readings file; a missing file means the start readings."""
        self.path = Path(path)

    def flats(self):
        """Gives the flats of the block."""
        return json.loads((DATA / "flats.json").read_text(encoding="utf-8"))

    def readings(self):
        """Gives every saved reading."""
        source = self.path if self.path.exists() else DATA / "start_readings.json"
        return json.loads(source.read_text(encoding="utf-8"))

    def save(self, flat, month, litres, note):
        """Writes one reading, replacing that flat's reading for that month."""
        data = self.readings()
        data.setdefault(flat, {})[month] = {"litres": litres, "note": note}
        temporary = self.path.with_name(self.path.name + ".new")
        temporary.write_text(json.dumps(data), encoding="utf-8")
        os.replace(temporary, self.path)
