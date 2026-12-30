"""The daily reminder job."""
from datetime import date, timedelta

from notifier import reminder_text

WAIT_DAYS = 3


def is_due(parcel, today):
    """Take a parcel record and a date; say whether it is old and not yet reminded today."""
    arrived = date.fromisoformat(parcel["arrived"])
    return today - arrived >= timedelta(days=WAIT_DAYS) and parcel["reminded"] != today.isoformat()


def run(store, notifier, today):
    """Take a Store, Notifier and date; remind about every due parcel on file.

    Gives the number of parcels reminded.
    """
    count = 0
    for parcel in store.on_file():
        if is_due(parcel, today):
            text = reminder_text(parcel["courier"], parcel["shelf"], parcel["code"])
            notifier.send(parcel["flat"], text)
            store.mark_reminded(parcel["id"], today)
            count += 1
    return count
