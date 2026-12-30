"""Emails waiting for the mail sender."""
import json


def send(path, to, subject, body):
    """Take the outbox path, address, subject and body and queue one email."""
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps({"to": to, "subject": subject, "body": body},
                                ensure_ascii=False) + "\n")
