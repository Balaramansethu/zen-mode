"""The "Make report" button. It only reads."""
from rules import month_before, parse_month

CENTS_PER_CUBIC_METRE = 250


def charge(used_litres):
    """Takes litres used, gives the charge in cents, halves rounded up."""
    return (used_litres * CENTS_PER_CUBIC_METRE + 500) // 1000


def line_for(flat, history, month):
    """Takes one flat and its readings, gives its report line for the month."""
    before = month_before(month)
    missing = [m for m in (before, month) if m not in history]
    used = None if missing else history[month]["litres"] - history[before]["litres"]
    return {
        "name": flat["name"],
        "used_litres": used,
        "charge_cents": None if used is None else charge(used),
        "missing": missing,
        "note": history.get(month, {}).get("note", ""),
    }


def make_report(store, body):
    """Gives a line for every flat, the total of the charges, and how many could not be worked out."""
    month = parse_month(body.get("month"))
    data = store.readings()
    lines = [line_for(flat, data.get(flat["id"], {}), month) for flat in store.flats()]
    return {
        "month": month,
        "lines": lines,
        "total_cents": sum(x["charge_cents"] for x in lines if x["charge_cents"] is not None),
        "missing_count": sum(1 for x in lines if x["used_litres"] is None),
    }
