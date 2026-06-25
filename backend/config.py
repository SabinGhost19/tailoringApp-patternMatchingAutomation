"""Runtime configuration, driven by environment variables with sane defaults."""
import glob
import os

# Project root (the directory that contains backend/ and frontend/).
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def resolve_archive_dir():
    """Locate the folder holding the .gemx files.

    Resolved by globbing rather than a hardcoded path, because the archive
    folder name uses Romanian diacritics whose byte form (NFC vs NFD) is not
    stable across the duplicated 'arhivă plotter' nesting.
    """
    override = os.environ.get("GEMX_ARCHIVE_DIR")
    if override and os.path.isdir(override):
        return override
    matches = glob.glob(os.path.join(BASE_DIR, "**", "*.gemx"), recursive=True)
    return os.path.dirname(matches[0]) if matches else None


def resolve_csv_dir():
    """Locate the folder with the per-person Gemini measurement CSVs
    (``TABELE DIMENSIUNI``), the seeding baseline. Resolved by globbing for the
    CSVs themselves to stay robust to the diacritic folder name.
    """
    override = os.environ.get("CROITOR_CSV_DIR")
    if override and os.path.isdir(override):
        return override
    matches = glob.glob(os.path.join(BASE_DIR, "**", "VESTON *.csv"), recursive=True)
    if not matches:
        matches = glob.glob(os.path.join(BASE_DIR, "**", "PANT *.csv"), recursive=True)
    return os.path.dirname(matches[0]) if matches else None


class Config:
    DB_PATH = os.environ.get("CROITOR_DB", os.path.join(BASE_DIR, "data", "croitor.sqlite"))
    STATIC_DIR = os.environ.get("CROITOR_STATIC", os.path.join(BASE_DIR, "backend", "static"))
    GEMX_ARCHIVE_DIR = resolve_archive_dir()
    CSV_DIR = resolve_csv_dir()
    MAX_CONTENT_LENGTH = 64 * 1024 * 1024  # cap for uploads (.gemx files can be large)
    JSON_AS_ASCII = False
