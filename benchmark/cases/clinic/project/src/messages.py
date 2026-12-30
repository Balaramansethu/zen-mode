"""Texts sent to patients."""
import json

import clock


def confirmation(name, doctor_name, start):
    """Take patient, doctor name and start datetime, give the confirmation text."""
    return f"{name}, you are booked with {doctor_name} on {clock.pretty(start)}."


def reminder(name, doctor_name, start):
    """Take patient, doctor name and start datetime, give the reminder text."""
    return f"{name}, a reminder: you see {doctor_name} tomorrow, {clock.pretty(start)}."


def send(outbox, phone, text):
    """Take the outbox path, a phone and a text, and queue the message."""
    with open(outbox, "a", encoding="utf-8") as handle:
        handle.write(json.dumps({"to": phone, "text": text}, ensure_ascii=False) + "\n")
