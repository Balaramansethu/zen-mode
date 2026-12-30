"""Orders and ticket codes in SQLite."""
import secrets
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY, show TEXT, name TEXT, email TEXT,
    quantity INTEGER, cents INTEGER, charge_id TEXT, status TEXT DEFAULT 'paid');
CREATE TABLE IF NOT EXISTS tickets (
    code TEXT PRIMARY KEY, order_id INTEGER, used INTEGER DEFAULT 0);
"""


class Store:
    """The box office records."""

    def __init__(self, path):
        """Take a database path and open it, creating tables if needed."""
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def add_order(self, show, name, email, quantity, cents, charge_id):
        """Take the order fields, save it with one new code per ticket, give (id, codes)."""
        codes = [secrets.token_hex(4).upper() for _ in range(quantity)]
        with self.db:
            order_id = self.db.execute(
                "INSERT INTO orders (show, name, email, quantity, cents, charge_id)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (show, name, email, quantity, cents, charge_id),
            ).lastrowid
            self.db.executemany(
                "INSERT INTO tickets (code, order_id) VALUES (?, ?)",
                [(code, order_id) for code in codes],
            )
        return order_id, codes

    def sales_count(self, show):
        """Take a show key and give the number of paid sales for it."""
        return self.db.execute(
            "SELECT COUNT(*) FROM orders WHERE show = ? AND status = 'paid'", (show,)
        ).fetchone()[0]

    def totals(self, show):
        """Take a show key and give (tickets, cents) over its paid orders."""
        row = self.db.execute(
            "SELECT COALESCE(SUM(quantity), 0), COALESCE(SUM(cents), 0)"
            " FROM orders WHERE show = ? AND status = 'paid'", (show,)
        ).fetchone()
        return row[0], row[1]

    def order(self, order_id):
        """Take an order id and give the order row, or None."""
        return self.db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()

    def mark_refunded(self, order_id):
        """Take an order id and set its status to 'refunded'."""
        with self.db:
            self.db.execute("UPDATE orders SET status = 'refunded' WHERE id = ?", (order_id,))

    def used_count(self, order_id):
        """Take an order id and give how many of its tickets were used at the door."""
        return self.db.execute(
            "SELECT COUNT(*) FROM tickets WHERE order_id = ? AND used = 1", (order_id,)
        ).fetchone()[0]

    def use_ticket(self, code):
        """Take a code; mark it used if it exists and is unused. Give True when it did."""
        with self.db:
            cur = self.db.execute("UPDATE tickets SET used = 1 WHERE code = ? AND used = 0", (code,))
        return cur.rowcount == 1
