"""Checks for what the concierge types."""


class InputError(ValueError):
    """Something typed at the desk cannot be used."""


def clean_flat(text):
    """Take a typed flat number and give it trimmed and upper-cased.

    Raises InputError when it is empty.
    """
    flat = (text or "").strip().upper()
    if not flat:
        raise InputError("Please give a flat number.")
    return flat


def clean_label(text, what):
    """Take a free text field and its name, give the trimmed text.

    Raises InputError when it is empty.
    """
    value = " ".join((text or "").split())
    if not value:
        raise InputError(f"Please give a {what}.")
    return value


def clean_code(text):
    """Take a typed pickup code and give it trimmed.

    Raises InputError when it is not six digits.
    """
    code = (text or "").strip()
    if len(code) != 6 or not code.isdigit():
        raise InputError("A pickup code has six digits.")
    return code
