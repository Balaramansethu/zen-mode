"""Checks for what is typed."""
import re
from datetime import date
from decimal import Decimal


class Refused(ValueError):
    """The input or action cannot be accepted; the message says why."""


def parse_date(text):
    """Take 'YYYY-MM-DD' and give the date."""
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        raise Refused("Give the date as YYYY-MM-DD.")
    try:
        return date.fromisoformat(text)
    except ValueError as error:
        raise Refused(f"There is no date {text}.") from error


def parse_hours(text):
    """Take typed hours and give a Decimal above 0, at most 24, with up to two decimals."""
    text = text.strip()
    if not re.fullmatch(r"[0-9]{1,2}(\.[0-9]{1,2})?", text) or not 0 < Decimal(text) <= 24:
        raise Refused("Hours must be a number like 1.5, above 0 and at most 24.")
    return Decimal(text)


def parse_month(text):
    """Take 'YYYY-MM' and give (year, month) as ints."""
    if not re.fullmatch(r"[1-9][0-9]{3}-(0[1-9]|1[0-2])", text):
        raise Refused("Give the month as YYYY-MM.")
    return int(text[:4]), int(text[5:])


def parse_description(text):
    """Take the work description and give it on one line; it must not be empty."""
    line = " ".join(text.split())
    if not line:
        raise Refused("Say what you did.")
    return line


def parse_number(text):
    """Take an invoice number like 'INV-0001' and give its integer part."""
    match = re.fullmatch(r"INV-([0-9]{4,})", text.strip().upper())
    if not match:
        raise Refused("Invoice numbers look like INV-0001.")
    return int(match.group(1))
