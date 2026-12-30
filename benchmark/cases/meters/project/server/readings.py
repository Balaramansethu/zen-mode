"""The "Send reading" button."""
from rules import Refused, parse_month, parse_note, parse_reading, shown


def list_flats(store, body):
    """Gives the flats for the drop-down list."""
    return {"flats": store.flats()}


def check_rising(history, month, litres):
    """Refuses a reading below any earlier month's or above any later month's."""
    for other, entry in sorted(history.items()):
        if other < month and litres < entry["litres"]:
            raise Refused(f"Not saved: {shown(litres)} is lower than the {shown(entry['litres'])} read in {other}.")
        if other > month and litres > entry["litres"]:
            raise Refused(f"Not saved: {shown(litres)} is higher than the {shown(entry['litres'])} read in {other}.")


def add_reading(store, body):
    """Checks and saves one flat's reading for one month."""
    flat = next((f for f in store.flats() if f["id"] == body.get("flat")), None)
    if flat is None:
        raise Refused("Choose a flat from the list.")
    month = parse_month(body.get("month"))
    litres = parse_reading(body.get("reading"))
    note = parse_note(body.get("note", ""))
    history = store.readings().get(flat["id"], {})
    check_rising(history, month, litres)
    store.save(flat["id"], month, litres, note)
    verb = "Corrected" if month in history else "Saved"
    return {"message": f"{verb}: {flat['name']}, {month}, reading {shown(litres)}."}
