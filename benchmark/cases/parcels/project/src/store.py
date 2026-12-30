"""Parcel records in SQLite."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS parcels (
    id INTEGER PRIMARY KEY,
    flat TEXT NOT NULL,
    courier TEXT NOT NULL,
    shelf TEXT NOT NULL,
    code TEXT NOT NULL,
    arrived TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting',
    reminded TEXT
)
"""


class Store:
    """All parcels the desk has ever taken in."""

    def __init__(self, path):
        """Take a database file path and open it, creating the table if needed."""
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute(SCHEMA)

    def add(self, flat, courier, shelf, code, arrived):
        """Take the parcel fields, save a waiting parcel and give its id."""
        with self.db:
            cur = self.db.execute(
                "INSERT INTO parcels (flat, courier, shelf, code, arrived) VALUES (?, ?, ?, ?, ?)",
                (flat, courier, shelf, code, arrived.isoformat()),
            )
        return cur.lastrowid

    def find_waiting(self, flat, code):
        """Take a flat and code, give the matching waiting parcel or None."""
        return self.db.execute(
            "SELECT * FROM parcels WHERE flat = ? AND code = ? AND status = 'waiting'",
            (flat, code),
        ).fetchone()

    def set_status(self, parcel_id, status):
        """Take a parcel id and a status ('collected' or 'returned') and save it."""
        with self.db:
            self.db.execute("UPDATE parcels SET status = ? WHERE id = ?", (status, parcel_id))

    def waiting(self):
        """Give all parcels with status 'waiting', ordered by shelf."""
        return self.db.execute(
            "SELECT * FROM parcels WHERE status = 'waiting' ORDER BY shelf, id"
        ).fetchall()

    def on_file(self):
        """Give all parcels that were not sent back to the courier, oldest first."""
        return self.db.execute(
            "SELECT * FROM parcels WHERE status != 'returned' ORDER BY id"
        ).fetchall()

    def mark_reminded(self, parcel_id, day):
        """Take a parcel id and a date, and record the last reminder day."""
        with self.db:
            self.db.execute(
                "UPDATE parcels SET reminded = ? WHERE id = ?", (day.isoformat(), parcel_id)
            )
