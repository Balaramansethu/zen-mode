"""What the desk does with a parcel."""
import secrets

from notifier import arrival_text
from validation import InputError, clean_code, clean_flat, clean_label


class Desk:
    """Takes parcels in, hands them out and sends them back."""

    def __init__(self, store, directory, notifier):
        """Take a Store, a Directory and a Notifier."""
        self.store = store
        self.directory = directory
        self.notifier = notifier

    def new_code(self, flat):
        """Take a flat and give a six digit code no waiting parcel of that flat uses."""
        while True:
            code = f"{secrets.randbelow(10**6):06d}"
            if not self.store.find_waiting(flat, code):
                return code

    def log_parcel(self, flat, courier, shelf, today):
        """Take the typed fields and today's date, save the parcel, text the flat.

        Gives (parcel id, code). Raises InputError for bad input or unknown flat.
        """
        flat = clean_flat(flat)
        courier = clean_label(courier, "courier")
        shelf = clean_label(shelf, "shelf").upper()
        if not self.directory.has_flat(flat):
            raise InputError(f"Nobody is listed for flat {flat}.")
        code = self.new_code(flat)
        parcel_id = self.store.add(flat, courier, shelf, code, today)
        self.notifier.send(flat, arrival_text(courier, shelf, code))
        return parcel_id, code

    def pick_up(self, flat, code):
        """Take flat and code, mark that parcel collected and give its record."""
        parcel = self.store.find_waiting(clean_flat(flat), clean_code(code))
        if parcel is None:
            raise InputError("No waiting parcel for that flat and code.")
        self.store.set_status(parcel["id"], "collected")
        return parcel

    def send_back(self, parcel_id):
        """Take a parcel number, mark that parcel returned and give its record."""
        parcel = next((p for p in self.store.waiting() if p["id"] == parcel_id), None)
        if parcel is None:
            raise InputError("No waiting parcel with that number.")
        self.store.set_status(parcel_id, "returned")
        return parcel
