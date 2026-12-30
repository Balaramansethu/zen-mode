"""Text messages to residents."""
import json


class Notifier:
    """Writes texts to the outbox that the SMS sender picks up."""

    def __init__(self, directory, outbox_path):
        """Take a Directory and the outbox file path."""
        self.directory = directory
        self.outbox_path = outbox_path

    def send(self, flat, message):
        """Take a flat and a message, queue a text to the flat's contact, give the phone."""
        contact = self.directory.contact_for(flat)
        line = {"to": contact["phone"], "text": f"Hi {contact['name']}, {message}"}
        with open(self.outbox_path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(line, ensure_ascii=False) + "\n")
        return contact["phone"]


def arrival_text(courier, shelf, code):
    """Take courier, shelf and code and give the arrival message."""
    return f"a {courier} parcel is waiting on shelf {shelf}. Your pickup code is {code}."


def reminder_text(courier, shelf, code):
    """Take courier, shelf and code and give the reminder message."""
    return f"your {courier} parcel is still on shelf {shelf}. Pickup code {code}."
