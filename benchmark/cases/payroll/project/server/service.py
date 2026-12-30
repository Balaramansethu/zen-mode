"""What each button does. Every function takes the store and the request, and gives the answer."""
from decimal import Decimal

from rules import Refused, amount, parse_date, parse_hours, parse_rate, to_cents, week_of


def find_worker(store, body):
    """Gives the worker named in the request, or refuses."""
    worker = store.worker(body.get("worker"))
    if worker is None:
        raise Refused("Choose a person from the list.")
    return worker


def list_workers(store, body):
    """Gives the workers for the drop-down lists."""
    return {"workers": store.workers()}


def save_hours(store, body):
    """Saves the hours of one person on one day, unless that week is already paid."""
    worker = find_worker(store, body)
    day = parse_date(body.get("date"))
    hundredths = parse_hours(body.get("hours"))
    week = week_of(day)
    if store.is_paid(week):
        raise Refused(f"The week of {week} is already paid, so its hours cannot be changed.")
    store.set_hours(worker["id"], day.isoformat(), week, hundredths)
    return {"message": f"Saved {hundredths / 100:g} hours for {worker['name']} on {day.isoformat()}."}


def change_rate(store, body):
    """Sets a new hourly rate for one person."""
    worker = find_worker(store, body)
    cents = parse_rate(body.get("rate"))
    store.set_rate(worker["id"], cents)
    return {"message": f"{worker['name']} now gets {cents / 100:.2f} an hour in weeks not yet paid."}


def run_payroll(store, body):
    """Works out and records the pay for the week holding the chosen date."""
    week = week_of(parse_date(body.get("date")))
    if store.is_paid(week):
        total = store.paid_total(week) / 100
        raise Refused(f"The week of {week} was already paid ({total:.2f} in total). Nothing was paid again.")
    days = store.week_hours(week)
    if not days:
        raise Refused(f"There are no hours in the week of {week}, so nothing was paid.")

    workers = {w["id"]: w for w in store.workers()}
    hours, exact = {}, {}
    for row in days:
        who = row["worker"]
        hours[who] = hours.get(who, 0) + row["hundredths"]
        exact[who] = exact.get(who, Decimal(0)) + amount(row["hundredths"], workers[who]["rate_cents"])

    payments = {who: to_cents(value) for who, value in exact.items()}
    store.record_run(week, payments)
    people = [
        {"name": w["name"], "hours": hours[who] / 100, "pay_cents": payments[who]}
        for who, w in workers.items()
        if who in payments
    ]
    return {"week": week, "people": people, "total_cents": sum(payments.values())}
