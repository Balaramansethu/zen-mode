"""Checks for what the website sends."""
import re
from datetime import datetime

import clock


class Invalid(ValueError):
    """The request cannot be accepted; the message says why."""


def check_text(data, key):
    """Take the request body and a key, give the trimmed non-empty text."""
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise Invalid(f"Please give your {key}.")
    return " ".join(value.split())


def check_phone(data):
    """Take the request body, give the phone as '+' and digits."""
    phone = re.sub(r"[ \-]", "", check_text(data, "phone"))
    if not re.fullmatch(r"\+?\d{7,15}", phone):
        raise Invalid("That phone number does not look right.")
    return phone


def check_slot(data, now):
    """Take the request body and the UTC now, give the wanted local start time.

    The time must be a future half hour, 09:00 to 16:30, Monday to Friday.
    """
    try:
        start = datetime.strptime(check_text(data, "time"), "%Y-%m-%dT%H:%M")
    except ValueError as error:
        raise Invalid("Please give the time as YYYY-MM-DDTHH:MM.") from error
    if start.weekday() > 4 or not 9 <= start.hour <= 16 or start.minute not in (0, 30):
        raise Invalid("We book half hours from 09:00 to 16:30, Monday to Friday.")
    if clock.to_utc(start) <= now:
        raise Invalid("That time has already passed.")
    return start
