"""Checks for box office input."""
import re

MAX_PER_ORDER = 6


class Refused(ValueError):
    """The action cannot be done; the message says why."""


def check_name(text):
    """Take the buyer's name and give it with single spaces; it must not be empty."""
    name = " ".join(text.split())
    if not name:
        raise Refused("Please give the buyer's name.")
    return name


def check_email(text):
    """Take an email address and give it trimmed; it must look like one."""
    email = text.strip()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise Refused("That email address does not look right.")
    return email


def check_quantity(text):
    """Take the typed number of tickets and give it as an int from 1 to 6."""
    if not re.fullmatch(r"[0-9]+", text) or not 1 <= int(text) <= MAX_PER_ORDER:
        raise Refused(f"You can buy 1 to {MAX_PER_ORDER} tickets.")
    return int(text)
