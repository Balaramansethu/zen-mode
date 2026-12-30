"""Checks on what was typed."""
import re
from decimal import Decimal

MONTH = re.compile(r"[1-9][0-9]{3}-(0[1-9]|1[0-2])")
READING = re.compile(r"[0-9]{1,7}(\.[0-9]{1,3})?")
NOTE_LIMIT = 200


class Refused(Exception):
    """A request that is not allowed; the text is shown to the person."""


def parse_month(text):
    """Takes "YYYY-MM", gives it back; refuses anything else."""
    if isinstance(text, str) and MONTH.fullmatch(text):
        return text
    raise Refused("Choose a month.")


def month_before(month):
    """Takes "YYYY-MM", gives the month just before it."""
    year, number = int(month[:4]), int(month[5:])
    return f"{year - 1:04d}-12" if number == 1 else f"{year:04d}-{number - 1:02d}"


def parse_reading(text):
    """Takes the typed meter number (cubic metres), gives whole litres."""
    if isinstance(text, str) and READING.fullmatch(text):
        return int(Decimal(text) * 1000)
    raise Refused("Type the meter number as a number of 0 or more, such as 128.4 (at most 3 decimals).")


def parse_note(text):
    """Takes the note, gives it unchanged; refuses one that is too long."""
    if not isinstance(text, str) or len(text) > NOTE_LIMIT:
        raise Refused(f"The note can be at most {NOTE_LIMIT} characters.")
    return text


def shown(litres):
    """Takes litres, gives cubic metres text such as "128.400"."""
    return f"{litres // 1000}.{litres % 1000:03d}"
