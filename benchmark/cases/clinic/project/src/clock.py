"""Clinic local time and the UTC time we store."""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

CLINIC_TZ = ZoneInfo("Europe/Madrid")


def now():
    """Give the current moment as an aware UTC datetime."""
    return datetime.now(timezone.utc)


def to_utc(local):
    """Take a naive clinic-local datetime and give it as aware UTC."""
    return local.replace(tzinfo=CLINIC_TZ).astimezone(timezone.utc)


def to_local(moment):
    """Take an aware datetime and give it in clinic local time."""
    return moment.astimezone(CLINIC_TZ)


def pretty(moment):
    """Take a datetime and give it as text like 'Tuesday 12 January at 09:00'."""
    return f"{moment:%A} {moment.day} {moment:%B} at {moment:%H:%M}"
