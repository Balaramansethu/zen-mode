"""Hours and invoices in SQLite."""
import sqlite3
from decimal import Decimal

SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
    id INTEGER PRIMARY KEY, client TEXT, day TEXT, hours TEXT, what TEXT, invoice INTEGER);
CREATE TABLE IF NOT EXISTS invoices (
    number INTEGER PRIMARY KEY, client TEXT, name TEXT, email TEXT, cents INTEGER,
    due TEXT, paid TEXT, reminded TEXT);
"""


class Store:
    """The books. Callers wrap changes in `with store.db:`."""

    def __init__(self, path):
        """Take a database path and open it, creating tables if needed."""
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def add_entry(self, client, day, hours, what):
        """Take client key, date, Decimal hours and description and save an unbilled entry."""
        self.db.execute(
            "INSERT INTO entries (client, day, hours, what) VALUES (?, ?, ?, ?)",
            (client, day.isoformat(), str(hours), what),
        )

    def unbilled(self, last_day):
        """Take a date; give {client: entries} not yet invoiced, dated up to that day."""
        grouped = {}
        for row in self.db.execute(
            "SELECT * FROM entries WHERE invoice IS NULL AND day <= ? ORDER BY client, day, id",
            (last_day.isoformat(),),
        ):
            entry = dict(row, hours=Decimal(row["hours"]))
            grouped.setdefault(row["client"], []).append(entry)
        return grouped

    def add_invoice(self, client, name, email, cents, due, entry_ids):
        """Take the invoice fields and its entry ids, save both and give the number."""
        number = self.db.execute(
            "INSERT INTO invoices (client, name, email, cents, due) VALUES (?, ?, ?, ?, ?)",
            (client, name, email, cents, due.isoformat()),
        ).lastrowid
        self.db.executemany(
            "UPDATE entries SET invoice = ? WHERE id = ?", [(number, i) for i in entry_ids]
        )
        return number

    def invoice(self, number):
        """Take a number and give the invoice row, or None."""
        return self.db.execute("SELECT * FROM invoices WHERE number = ?", (number,)).fetchone()

    def unpaid(self):
        """Give all invoices with no payment date, by number."""
        return self.db.execute(
            "SELECT * FROM invoices WHERE paid IS NULL ORDER BY number"
        ).fetchall()

    def set_paid(self, number, day):
        """Take a number and date and record the payment."""
        self.db.execute("UPDATE invoices SET paid = ? WHERE number = ?", (day.isoformat(), number))

    def set_reminded(self, number, day):
        """Take a number and date and record the last reminder."""
        self.db.execute(
            "UPDATE invoices SET reminded = ? WHERE number = ?", (day.isoformat(), number)
        )
