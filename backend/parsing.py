"""Pure helpers for value parsing and CSV sniffing.

Kept free of Flask so they can be unit-tested in isolation.
"""
import csv
import re
import unicodedata

# Leading numeric run, allowing a comma decimal separator (Romanian Excel).
_NUM_RE = re.compile(r"^\s*(-?\d+(?:[.,]\d+)?)")


def parse_measure(raw):
    """Extract a leading number and any trailing note from a raw cell.

    Examples:
        "100-BURTA" -> (100.0, "BURTA")
        "46-LUCRAT" -> (46.0, "LUCRAT")
        "85"        -> (85.0, None)
        "85,5"      -> (85.5, None)
        ""/None     -> (None, None)
    """
    if raw is None:
        return None, None
    s = str(raw).strip()
    if s == "":
        return None, None
    m = _NUM_RE.match(s)
    if not m:
        return None, s or None
    value = float(m.group(1).replace(",", "."))
    rest = s[m.end():].strip(" -\t")
    return value, (rest or None)


def coerce_float(value):
    """Best-effort conversion to float; returns None when no number is present."""
    if value is None:
        return None
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    parsed, _ = parse_measure(value)
    return parsed


def strip_diacritics(text):
    if text is None:
        return ""
    return "".join(
        c for c in unicodedata.normalize("NFD", str(text))
        if unicodedata.category(c) != "Mn"
    )


def norm_key(text):
    """Normalise a string for diacritic/case-insensitive comparison."""
    return strip_diacritics(text).casefold().strip()


def sniff_csv(raw_bytes):
    """Decode CSV bytes and detect the delimiter.

    Handles UTF-8 (with/without BOM), common Romanian legacy encodings,
    and a leading ``sep=;`` hint line written by Excel. Returns (text, delimiter).
    """
    text = None
    for enc in ("utf-8-sig", "utf-8", "cp1250", "latin2"):
        try:
            text = raw_bytes.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    if text is None:
        text = raw_bytes.decode("utf-8", errors="replace")

    lines = text.splitlines()
    if lines and lines[0].lower().startswith("sep="):
        delimiter = (lines[0].split("=", 1)[1].strip()[:1] or ";")
        return "\n".join(lines[1:]), delimiter

    sample = "\n".join(lines[:5])
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=";,\t")
        return text, dialect.delimiter
    except csv.Error:
        first = lines[0] if lines else ""
        return text, (";" if first.count(";") >= first.count(",") else ",")
