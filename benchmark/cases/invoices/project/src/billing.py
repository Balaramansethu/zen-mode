"""Noting hours, making invoices, payments and reminders."""
import calendar
import json
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import outbox
import render
from store import Store
from validation import Refused, parse_date, parse_description, parse_hours, parse_month, parse_number

DUE_DAYS = 14
REMIND_EVERY = timedelta(days=7)


class Books:
    """The translator's billing."""

    def __init__(self, data_dir):
        """Take the data folder."""
        self.data = Path(data_dir)
        self.clients = json.loads((self.data / "clients.json").read_text(encoding="utf-8"))
        self.store = Store(self.data / "books.db")
        self.outbox = self.data / "outbox.jsonl"

    def note(self, client, day, hours, what):
        """Take the typed fields, check them and save one entry."""
        client = client.strip().lower()
        if client not in self.clients:
            raise Refused(f"Unknown client. Known: {', '.join(sorted(self.clients))}.")
        fields = (client, parse_date(day), parse_hours(hours), parse_description(what))
        with self.store.db:
            self.store.add_entry(*fields)

    def make_invoices(self, month, today):
        """Take 'YYYY-MM' and today's date; invoice each client with unbilled hours.

        Gives (label, client name, cents) per invoice made.
        """
        year, number = parse_month(month)
        last_day = date(year, number, calendar.monthrange(year, number)[1])
        work = self.store.unbilled(last_day)
        missing = sorted(set(work) - set(self.clients))
        if missing:
            raise Refused(f"No client details for: {', '.join(missing)}. Nothing was invoiced.")
        return [self._invoice(key, entries, today) for key, entries in work.items()]

    def _invoice(self, key, entries, today):
        """Take a client key, its entries and today; save, write and email one invoice."""
        client = self.clients[key]
        rate = Decimal(client["rate"])
        due = today + timedelta(days=DUE_DAYS)
        cents = sum(render.line_cents(e["hours"], rate) for e in entries)
        with self.store.db:
            number = self.store.add_invoice(
                key, client["name"], client["email"], cents, due, [e["id"] for e in entries])
            text = render.invoice_text(number, client["name"], today, due, rate, entries)
            folder = self.data / "invoices"
            folder.mkdir(exist_ok=True)
            (folder / f"{render.label(number)}.txt").write_text(text, encoding="utf-8")
            outbox.send(self.outbox, client["email"], f"Invoice {render.label(number)}", text)
        return render.label(number), client["name"], cents

    def pay(self, label, today):
        """Take an invoice number and date and mark it paid."""
        number = parse_number(label)
        invoice = self.store.invoice(number)
        if invoice is None:
            raise Refused(f"There is no invoice {label}.")
        if invoice["paid"]:
            raise Refused(f"{label} was already marked paid on {invoice['paid']}.")
        with self.store.db:
            self.store.set_paid(number, today)

    def remind(self, today):
        """Take today's date; email a reminder for each overdue invoice not reminded this week.

        Gives the invoice labels reminded.
        """
        sent = []
        for inv in self.store.unpaid():
            last = inv["reminded"]
            if today <= date.fromisoformat(inv["due"]):
                continue
            if last and today - date.fromisoformat(last) < REMIND_EVERY:
                continue
            label = render.label(inv["number"])
            body = (f"Hello {inv['name']},\n\ninvoice {label} for {render.euros(inv['cents'])} "
                    f"was due on {inv['due']} and is still open.")
            with self.store.db:
                outbox.send(self.outbox, inv["email"], f"Reminder: {label}", body)
                self.store.set_reminded(inv["number"], today)
            sent.append(label)
        return sent
