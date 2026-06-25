"""Runtime configuration.

Works both in normal (dev) mode and when packaged as a PyInstaller executable
(``sys.frozen``). In dev nothing changes versus the original layout. When frozen:

  * read-only bundled resources (static SPA, schema.sql, seed archive) live under
    ``sys._MEIPASS``;
  * writable data (the SQLite DB and the .gemx archive that uploads write into)
    lives in a ``date/`` folder next to the executable;
  * on first run ``bootstrap()`` copies the bundled .gemx archive into the
    writable archive (so uploads can write next to it) and the DB is seeded from
    the bundled, read-only Gemini measurement CSVs.
"""
import glob
import os
import shutil
import sys

# Project root in dev (the folder containing backend/ and frontend/).
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FROZEN = getattr(sys, "frozen", False)
# Read-only resource root: the PyInstaller bundle when frozen, else the project.
BUNDLE_DIR = getattr(sys, "_MEIPASS", BASE_DIR)
# Writable data root: next to the executable when frozen, the project root in dev.
APP_DATA = os.path.join(os.path.dirname(sys.executable), "date") if FROZEN else BASE_DIR


def resolve_archive_dir():
    """Folder that holds the .gemx files (and where uploads are written).

    In dev it is resolved by globbing (the archive folder name uses Romanian
    diacritics whose NFC/NFD byte form is not stable). When frozen it is a
    writable folder next to the executable, populated by ``bootstrap()``.
    """
    override = os.environ.get("GEMX_ARCHIVE_DIR")
    if override and os.path.isdir(override):
        return override
    if FROZEN:
        return os.path.join(APP_DATA, "arhiva_gemx")
    matches = glob.glob(os.path.join(BASE_DIR, "**", "*.gemx"), recursive=True)
    return os.path.dirname(matches[0]) if matches else None


def _bundled_seed_dir():
    """Read-only .gemx seed assets inside the bundle."""
    return os.path.join(BUNDLE_DIR, "seed_archive")


def resolve_csv_dir():
    """Folder with the Gemini measurement CSVs (the seeding baseline).

    Read-only: when frozen it is the bundled ``seed_csv`` folder; in dev it is
    resolved by globbing for the CSVs (diacritic-safe).
    """
    override = os.environ.get("CROITOR_CSV_DIR")
    if override and os.path.isdir(override):
        return override
    if FROZEN:
        return os.path.join(BUNDLE_DIR, "seed_csv")
    matches = glob.glob(os.path.join(BASE_DIR, "**", "VESTON *.csv"), recursive=True)
    if not matches:
        matches = glob.glob(os.path.join(BASE_DIR, "**", "PANT *.csv"), recursive=True)
    return os.path.dirname(matches[0]) if matches else None


class Config:
    DB_PATH = os.environ.get("CROITOR_DB", os.path.join(APP_DATA, "data", "croitor.sqlite"))
    STATIC_DIR = os.environ.get("CROITOR_STATIC", os.path.join(BUNDLE_DIR, "backend", "static"))
    GEMX_ARCHIVE_DIR = resolve_archive_dir()
    CSV_DIR = resolve_csv_dir()
    MAX_CONTENT_LENGTH = 64 * 1024 * 1024  # cap for uploads (.gemx files can be large)
    JSON_AS_ASCII = False


def bootstrap():
    """Prepare writable folders and, when frozen, seed the archive from the bundle.

    Safe to call on every start: it only copies the seed archive the first time
    (when the writable archive has no .gemx files yet).
    """
    os.makedirs(os.path.join(APP_DATA, "data"), exist_ok=True)
    if not FROZEN:
        return
    archive = Config.GEMX_ARCHIVE_DIR
    os.makedirs(archive, exist_ok=True)
    seed_dir = _bundled_seed_dir()
    already = glob.glob(os.path.join(archive, "*.gemx"))
    if os.path.isdir(seed_dir) and not already:
        for name in os.listdir(seed_dir):
            src = os.path.join(seed_dir, name)
            if os.path.isfile(src):
                shutil.copy2(src, os.path.join(archive, name))
