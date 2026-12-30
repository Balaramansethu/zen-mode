"""The payslip that can be asked for after a week is paid."""
from decimal import Decimal

from rules import Refused, amount, parse_date, to_cents, week_of


def payslip(store, body):
    """Builds the payslip of one person for a paid week: the days worked and the pay for them."""
    worker = store.worker(body.get("worker"))
    if worker is None:
        raise Refused("Choose a person from the list.")
    week = week_of(parse_date(body.get("date")))
    if not store.is_paid(week):
        raise Refused(f"The week of {week} has not been paid yet.")
    days = [d for d in store.week_hours(week) if d["worker"] == worker["id"]]
    if not days:
        raise Refused(f"{worker['name']} had no hours in the week of {week}.")
    exact = sum((amount(d["hundredths"], worker["rate_cents"]) for d in days), Decimal(0))
    return {
        "name": worker["name"],
        "week": week,
        "days": [{"date": d["day"], "hours": d["hundredths"] / 100} for d in days],
        "hours": sum(d["hundredths"] for d in days) / 100,
        "pay_cents": to_cents(exact),
    }
