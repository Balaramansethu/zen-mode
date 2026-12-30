"""All reading and writing of the SQLite file."""
import json
import sqlite3
from pathlib import Path

SEED = Path(__file__).resolve().parent.parent / "data" / "workers.json"
SCHEMA = """
CREATE TABLE IF NOT EXISTS workers (id TEXT PRIMARY KEY, name TEXT, rate_cents INTEGER);
CREATE TABLE IF NOT EXISTS hours (worker TEXT, day TEXT, week TEXT, hundredths INTEGER, PRIMARY KEY (worker, day));
CREATE TABLE IF NOT EXISTS runs (week TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS payments (week TEXT, worker TEXT, cents INTEGER, PRIMARY KEY (week, worker));
"""


class Store:
    def __init__(self, path):
        """Opens (or creates) the database and adds any seed worker that is missing."""
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        with self.db:
            self.db.executemany(
                "INSERT OR IGNORE INTO workers VALUES (:id, :name, :rate_cents)",
                json.loads(SEED.read_text(encoding="utf-8")),
            )

    def workers(self):
        """Gives all workers, by name."""
        return [dict(r) for r in self.db.execute("SELECT * FROM workers ORDER BY name")]

    def worker(self, worker_id):
        """Takes an id, gives that worker or None."""
        row = self.db.execute("SELECT * FROM workers WHERE id = ?", (str(worker_id),)).fetchone()
        return dict(row) if row else None

    def set_rate(self, worker_id, cents):
        """Sets a worker's hourly rate."""
        with self.db:
            self.db.execute("UPDATE workers SET rate_cents = ? WHERE id = ?", (cents, worker_id))

    def set_hours(self, worker_id, day, week, hundredths):
        """Saves one day's hours, replacing what that day had."""
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO hours VALUES (?, ?, ?, ?)", (worker_id, day, week, hundredths))

    def week_hours(self, week):
        """Takes a week, gives its days that have hours above zero."""
        query = "SELECT worker, day, hundredths FROM hours WHERE week = ? AND hundredths > 0 ORDER BY day"
        return [dict(r) for r in self.db.execute(query, (week,))]

    def is_paid(self, week):
        """Says whether the week has been paid."""
        return self.db.execute("SELECT 1 FROM runs WHERE week = ?", (week,)).fetchone() is not None

    def record_run(self, week, payments):
        """Marks the week paid and writes what each worker got, in one transaction."""
        with self.db:
            self.db.execute("INSERT INTO runs VALUES (?)", (week,))
            self.db.executemany(
                "INSERT INTO payments VALUES (?, ?, ?)", [(week, w, cents) for w, cents in payments.items()]
            )

    def paid_total(self, week):
        """Takes a paid week, gives the total cents paid for it."""
        return self.db.execute("SELECT SUM(cents) FROM payments WHERE week = ?", (week,)).fetchone()[0]
