"""Seed the reference database from the per-person Gemini measurement CSVs
(``TABELE DIMENSIUNI/VESTON *.csv`` and ``PANT *.csv``).

Each person has a veston CSV and a pantaloni CSV; the target measurements are
extracted from each and the .gemx filenames attached. Idempotent (upsert by
name). Run with:  python -m backend.seed  [--reset]
"""
import argparse
import glob
import os
import re
import sys

from backend.config import Config, resolve_csv_dir
from backend.db import connect, count_persons, init_schema, upsert_person
from backend.parsing import strip_diacritics
from backend.seed_data import PANT_CSV_MAP, PERSON_FILE_MAP, VESTON_CSV_MAP


def _norm(text):
    """Uppercase, strip diacritics, drop every non-alphanumeric character."""
    return re.sub(r"[^A-Z0-9]", "", strip_diacritics(text or "").upper())


def _read_text(path):
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "utf-8", "cp1250", "latin2"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def parse_measure_csv(path):
    """Return (base_size, {normalised_measure_name: value}) for one Gemini CSV."""
    lines = _read_text(path).splitlines()
    base_size = None
    header_idx = None
    for i, line in enumerate(lines):
        if line.startswith("Marime de baza"):
            base_size = line.split(":", 1)[1].split(";")[0].strip()
        if "Nume piesa" in line and "Prescurtare" in line:
            header_idx = i
            break

    measures = {}
    if header_idx is not None:
        for line in lines[header_idx + 1:]:
            parts = line.split(";")
            if len(parts) < 5:
                continue
            name, kind, value = parts[1].strip(), parts[3].strip(), parts[4].strip()
            if kind != "Masuratoare" or not name:
                continue
            try:
                measures[_norm(name)] = float(value.replace(",", "."))
            except ValueError:
                continue
    return base_size, measures


def index_csvs(csv_dir):
    """Map normalised person name -> {'veston': path, 'pant': path}."""
    index = {}
    for path in glob.glob(os.path.join(csv_dir, "*.csv")):
        base = os.path.basename(path)[:-4]
        upper = base.upper()
        if upper.startswith("VESTON"):
            garment, name = "veston", base[len("VESTON"):]
        elif upper.startswith("PANT"):
            garment, name = "pant", base[len("PANT"):]
        else:
            continue
        index.setdefault(_norm(name), {})[garment] = path
    return index


def build_person(nume, veston_path, pant_path):
    """Assemble a person row from their veston + pantaloni CSVs."""
    person = {"nume": nume}

    if veston_path:
        base_size, measures = parse_measure_csv(veston_path)
        person["vst"] = base_size
        for src_name, field in VESTON_CSV_MAP.items():
            person[field] = measures.get(src_name)
    if pant_path:
        base_size, measures = parse_measure_csv(pant_path)
        person["pnt"] = base_size
        for src_name, field in PANT_CSV_MAP.items():
            person[field] = measures.get(src_name)

    jacket, pants = PERSON_FILE_MAP[nume]
    person["jacket_file"] = jacket
    person["pants_file"] = pants
    return person


def seed(db_path, reset=False, csv_dir=None):
    csv_dir = csv_dir or resolve_csv_dir()
    if not csv_dir or not os.path.isdir(csv_dir):
        raise FileNotFoundError("Folderul cu CSV-urile de măsurători nu a fost găsit.")

    index = index_csvs(csv_dir)
    con = connect(db_path)
    try:
        if reset:
            con.execute("DROP TABLE IF EXISTS persons")
            con.commit()
        init_schema(con)

        inserted = updated = missing = 0
        for nume in PERSON_FILE_MAP:
            entry = index.get(_norm(nume))
            if not entry:
                missing += 1
                continue
            person = build_person(nume, entry.get("veston"), entry.get("pant"))
            if upsert_person(con, person) == "insert":
                inserted += 1
            else:
                updated += 1
        con.commit()
        total = count_persons(con)
    finally:
        con.close()

    return {"inserted": inserted, "updated": updated, "missing": missing,
            "total": total, "source": csv_dir}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Seed reference DB from the Gemini measurement CSVs.")
    parser.add_argument("--reset", action="store_true", help="Drop and rebuild the table.")
    args = parser.parse_args(argv)

    result = seed(Config.DB_PATH, reset=args.reset)
    print(
        f"Seed complet: {result['inserted']} inserate, {result['updated']} actualizate, "
        f"{result['total']} în total"
        + (f" ({result['missing']} fără CSV)" if result["missing"] else "")
        + f".\nSursă: {result['source']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
