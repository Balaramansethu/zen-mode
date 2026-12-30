"""Checks on what was typed, and the pay formula."""
import re
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

FULL_WEEK = 40 * 100  # hours are held in hundredths
NUMBER = re.compile(r"[0-9]{1,4}(\.[0-9]{1,2})?")


class Refused(Exception):
    """A request that is not allowed; the text is shown to the person."""


def parse_date(text):
    """Takes "YYYY-MM-DD", gives a date; refuses anything else."""
    if isinstance(text, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        try:
            return date.fromisoformat(text)
        except ValueError:
            pass
    raise Refused("Choose a real date.")


def week_of(day):
    """Takes a date, gives the Monday of its week as text."""
    return (day - timedelta(days=day.weekday())).isoformat()


def parse_hours(text):
    """Takes the typed hours, gives hundredths of an hour from 0 to 2400."""
    if isinstance(text, str) and NUMBER.fullmatch(text) and Decimal(text) <= 24:
        return int(Decimal(text) * 100)
    raise Refused("Hours must be a number from 0 to 24 for one day, such as 7.5.")


def parse_rate(text):
    """Takes the typed hourly rate, gives it in cents; it must be above zero."""
    if isinstance(text, str) and NUMBER.fullmatch(text) and Decimal(text) > 0:
        return int(Decimal(text) * 100)
    raise Refused("The rate must be a number above zero, such as 15.50.")


def amount(hundredths, rate_cents):
    """Gives the exact pay in cents (not rounded) for the hours: the first 40 at the rate, the rest at 1.5 times."""
    normal = min(hundredths, FULL_WEEK)
    extra = hundredths - normal
    return Decimal(rate_cents) * (normal + extra * Decimal("1.5")) / 100


def to_cents(exact):
    """Takes an exact amount in cents, gives whole cents, halves rounded up."""
    return int(exact.quantize(Decimal(1), rounding=ROUND_HALF_UP))
