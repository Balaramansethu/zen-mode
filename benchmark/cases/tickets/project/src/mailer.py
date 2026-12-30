"""Ticket emails."""
import json


def ticket_email(name, title, codes):
    """Take buyer name, show title and codes, give the email body."""
    listed = "\n".join(f"  {code}" for code in codes)
    return f"Hello {name},\n\nYour tickets for {title}:\n{listed}\n\nShow one code each at the door."


def send(outbox_path, address, subject, body):
    """Take the outbox path, address, subject and body and queue the email."""
    with open(outbox_path, "a", encoding="utf-8") as handle:
        line = {"to": address, "subject": subject, "body": body}
        handle.write(json.dumps(line, ensure_ascii=False) + "\n")
