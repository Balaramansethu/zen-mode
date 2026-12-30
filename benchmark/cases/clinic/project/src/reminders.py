"""Job that texts patients the day before."""
import argparse
from datetime import datetime, timedelta

import clock
import messages
from service import Clinic


def due(item, now):
    """Take an appointment and the UTC now; say whether it is tomorrow and not yet reminded."""
    start = clock.to_local(datetime.fromisoformat(item["start"]))
    tomorrow = clock.to_local(now).date() + timedelta(days=1)
    return start.date() == tomorrow and not item["cancelled"] and not item["reminded"]


def run(clinic, now):
    """Take the clinic and the UTC now, send due reminders and give how many."""
    count = 0
    for item in clinic.store.all():
        if due(item, now):
            start = datetime.fromisoformat(item["start"])
            text = messages.reminder(item["name"], clinic.doctors[item["doctor"]], start)
            messages.send(clinic.outbox, item["phone"], text)
            clinic.store.update(item["id"], reminded=True)
            count += 1
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="data")
    parser.add_argument("--now", type=datetime.fromisoformat, help="with offset, for reruns")
    options = parser.parse_args()
    print(f"{run(Clinic(options.data), options.now or clock.now())} reminder(s) sent.")
