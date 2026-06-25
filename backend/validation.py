"""Payload validation/cleaning shared by the create/update/import routes."""
from backend.fields import FIELDS
from backend.parsing import coerce_float

_FIELD_BY_KEY = {f["key"]: f for f in FIELDS}


class BadField(Exception):
    """Raised when a numeric field receives a non-numeric value."""

    def __init__(self, field):
        self.field = field
        super().__init__(field)


def clean_payload(raw):
    """Whitelist known columns, coerce numbers, trim text. Unknown keys ignored.

    Raises BadField(field) if a numeric field holds an unparseable value.
    """
    cleaned = {}
    for key, value in raw.items():
        field = _FIELD_BY_KEY.get(key)
        if field is None:
            continue
        if field["kind"] == "number":
            if value in ("", None):
                cleaned[key] = None
            else:
                number = coerce_float(value)
                if number is None:
                    raise BadField(key)
                cleaned[key] = number
        else:
            cleaned[key] = (str(value).strip() or None) if value is not None else None
    return cleaned
