"""Money and invoice text."""
from decimal import ROUND_HALF_UP, Decimal


def line_cents(hours, rate):
    """Take Decimal hours and rate in euros; give the line amount in cents, half up."""
    return int((hours * rate * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def euros(cents):
    """Take cents and give text like '12.05 EUR'."""
    return f"{cents // 100}.{cents % 100:02d} EUR"


def label(number):
    """Take an invoice number and give 'INV-0001' style text."""
    return f"INV-{number:04d}"


def invoice_text(number, name, issued, due, rate, entries):
    """Take the header fields, rate and entries; give the full invoice text."""
    lines = [f"Invoice {label(number)}", f"To: {name}", f"Issued: {issued}", f"Due: {due}", ""]
    total = 0
    for entry in entries:
        cents = line_cents(entry["hours"], rate)
        total += cents
        lines.append(f"{entry['day']}  {entry['what']}  {entry['hours']} h x {rate} = {euros(cents)}")
    lines += ["", f"Total: {euros(total)}", ""]
    return "\n".join(lines)
