"""Stand-in for the card processor, with a ledger of money moved."""
import json
import uuid


class Declined(Exception):
    """The card was refused."""


class CardGateway:
    """Charges and refunds cards, writing each movement to a ledger file."""

    def __init__(self, ledger_path):
        """Take the ledger file path."""
        self.ledger_path = ledger_path

    def _write(self, entry):
        """Take a ledger entry and append it."""
        with open(self.ledger_path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry) + "\n")

    def charge(self, token, cents):
        """Take a card token and an amount, give a charge id; raise Declined if refused."""
        if not token or token.startswith("tok_declined"):
            raise Declined()
        charge_id = "ch_" + uuid.uuid4().hex[:12]
        self._write({"type": "charge", "id": charge_id, "cents": cents})
        return charge_id

    def refund(self, charge_id, cents):
        """Take a charge id and an amount and pay it back."""
        self._write({"type": "refund", "id": charge_id, "cents": cents})
