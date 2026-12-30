"""Selling, refunding, admitting and reporting."""
import json
from pathlib import Path

import mailer
from payments import CardGateway, Declined
from store import Store
from validation import Refused, check_email, check_name, check_quantity


class BoxOffice:
    """The hall's box office."""

    def __init__(self, data_dir):
        """Take the data folder."""
        data = Path(data_dir)
        self.shows = json.loads((data / "shows.json").read_text(encoding="utf-8"))
        self.store = Store(data / "boxoffice.db")
        self.gateway = CardGateway(data / "ledger.jsonl")
        self.outbox = data / "outbox.jsonl"

    def show(self, key):
        """Take a show key and give its details; raise Refused if unknown."""
        if key not in self.shows:
            raise Refused(f"There is no show called {key}.")
        return self.shows[key]

    def seats_left(self, key):
        """Take a show key and give the hall's seats minus what has been sold."""
        return self.show(key)["seats"] - self.store.sales_count(key)

    def buy(self, name, email, key, quantity, token):
        """Take the typed order; charge, save and email it. Give (order id, seats left)."""
        name, email = check_name(name), check_email(email)
        quantity = check_quantity(quantity)
        show = self.show(key)
        if quantity > self.seats_left(key):
            raise Refused(f"Only {self.seats_left(key)} seats are left.")
        cents = show["price_cents"] * quantity
        try:
            charge_id = self.gateway.charge(token, cents)
        except Declined as error:
            raise Refused("The card was declined. Nothing was sold.") from error
        order_id, codes = self.store.add_order(key, name, email, quantity, cents, charge_id)
        body = mailer.ticket_email(name, show["title"], codes)
        mailer.send(self.outbox, email, f"Your tickets: {show['title']}", body)
        return order_id, self.seats_left(key)

    def refund(self, order_id):
        """Take an order id, pay the money back and mark the order refunded. Give the cents."""
        order = self.store.order(order_id)
        if order is None or order["status"] != "paid":
            raise Refused("There is no paid order with that number.")
        if self.store.used_count(order_id):
            raise Refused("Someone on this order already came in. No refund.")
        self.gateway.refund(order["charge_id"], order["cents"])
        self.store.mark_refunded(order_id)
        return order["cents"]

    def admit(self, code):
        """Take a typed code and say whether it is an unused ticket, using it up if so."""
        return self.store.use_ticket(code.strip().upper())

    def report(self):
        """Give (title, tickets sold, money in cents) for every show."""
        return [(show["title"], *self.store.totals(key)) for key, show in self.shows.items()]
