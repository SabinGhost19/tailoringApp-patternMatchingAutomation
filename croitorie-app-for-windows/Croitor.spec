# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Croitor — one-folder build.

Build (on Windows, after installing deps + building the frontend):
    pyinstaller --noconfirm Croitor.spec
Result: dist/Croitor/  (run Croitor.exe). Zip that folder to distribute.

To produce a single .exe instead of a folder, replace the COLLECT(...) block
with the one-file EXE form noted at the bottom of this file.
"""
import glob
import os

# Seed assets are located by recursive globs (which list directories rather than
# matching the diacritic folder name, whose NFC/NFD byte form is not stable):
#   * .gemx files  -> bundled, then copied to a writable folder on first run
#     (so uploads can be saved next to them);
#   * Gemini measurement CSVs -> bundled read-only, read directly when seeding.
def _not_under_build(path):
    parts = path.split(os.sep)
    return "build" not in parts and "dist" not in parts


_gemx = sorted(p for p in glob.glob(os.path.join("**", "*.gemx"), recursive=True) if _not_under_build(p))
_csv = sorted(
    p for p in glob.glob(os.path.join("**", "*.csv"), recursive=True)
    if _not_under_build(p) and os.path.basename(p).upper().startswith(("VESTON ", "PANT "))
)
assert _gemx, "Nu am gasit fisiere .gemx de seed langa Croitor.spec"
assert _csv, "Nu am gasit CSV-urile de masuratori (TABELE DIMENSIUNI) langa Croitor.spec"

datas = [(path, "seed_archive") for path in _gemx]
datas += [(path, "seed_csv") for path in _csv]
datas += [
    ("backend/static", "backend/static"),  # the built Vue SPA
    ("backend/schema.sql", "backend"),      # DB schema, read at startup
]

hiddenimports = ["waitress"]

a = Analysis(
    ["run_server.py"],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["numpy", "tkinter", "pandas", "matplotlib"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Croitor",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,           # shows the URL + logs; close window to stop the server
    disable_windowed_traceback=False,
    argv_emulation=False,
    icon=None,              # optional: provide a .ico path here
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="Croitor",
)

# --- One-file alternative (replace EXE+COLLECT above with this) ---------------
# exe = EXE(
#     pyz, a.scripts, a.binaries, a.datas, [],
#     name="Croitor", console=True, upx=False, icon=None,
# )
