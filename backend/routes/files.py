"""Download a person's .gemx pattern file, and upload a new one."""
import os
import re

from flask import Blueprint, current_app, jsonify, request, send_from_directory

from backend.db import get_db, get_person, update_person
from backend.parsing import strip_diacritics

bp = Blueprint("files", __name__, url_prefix="/api/files")

_GARMENT_FIELD = {"veston": "jacket_file", "pantaloni": "pants_file"}
_GARMENT_PREFIX = {"veston": "VUB", "pantaloni": "PUB"}


def generate_gemx_name(nume, garment, archive_dir):
    """Build a new, unique .gemx filename in the project's existing convention.

    Format: <PREFIX>-<SURNAME><FIRST-INITIAL>.gemx, e.g. "BIVOLARU ALEXANDRU"
    + veston -> "VUB-BIVOLARUA.gemx". Diacritics stripped, uppercased. If that
    name already exists on disk it is suffixed (-2, -3, ...) so an existing file
    is never overwritten.
    """
    prefix = _GARMENT_PREFIX[garment]
    parts = strip_diacritics(nume or "").upper().split()
    surname = parts[0] if parts else "CLIENT"
    initial = parts[1][0] if len(parts) > 1 else ""
    base = re.sub(r"[^A-Z0-9]", "", f"{surname}{initial}") or "CLIENT"
    stem = f"{prefix}-{base}"

    name = f"{stem}.gemx"
    counter = 2
    while os.path.exists(os.path.join(archive_dir, name)):
        name = f"{stem}-{counter}.gemx"
        counter += 1
    return name


@bp.get("/<garment>/<int:person_id>")
def download(garment, person_id):
    field = _GARMENT_FIELD.get(garment)
    if field is None:
        return jsonify(error="Tip articol invalid (folosește 'veston' sau 'pantaloni')"), 400

    con = get_db()
    person = get_person(con, person_id)
    if not person:
        return jsonify(error="Persoana nu a fost găsită"), 404

    filename = person.get(field)
    if not filename:
        return jsonify(error="Persoana nu are un fișier asociat pentru acest articol"), 404

    archive = current_app.config.get("GEMX_ARCHIVE_DIR")
    # Look the filename up from the DB and serve via send_from_directory, which
    # blocks path traversal -- never build a path from raw client input.
    if not archive or not os.path.isfile(os.path.join(archive, filename)):
        return jsonify(error="Fișierul .gemx nu a fost găsit în arhivă", file=filename), 404

    return send_from_directory(archive, filename, as_attachment=True)


@bp.post("/upload/<garment>/<int:person_id>")
def upload(garment, person_id):
    field = _GARMENT_FIELD.get(garment)
    if field is None:
        return jsonify(error="Tip articol invalid (folosește 'veston' sau 'pantaloni')"), 400

    con = get_db()
    person = get_person(con, person_id)
    if not person:
        return jsonify(error="Persoana nu a fost găsită"), 404

    if "file" not in request.files or not request.files["file"].filename:
        return jsonify(error="Lipsește fișierul (.gemx)"), 400
    upload_file = request.files["file"]
    if not upload_file.filename.lower().endswith(".gemx"):
        return jsonify(error="Fișierul trebuie să aibă extensia .gemx"), 400

    archive = current_app.config.get("GEMX_ARCHIVE_DIR")
    if not archive or not os.path.isdir(archive):
        return jsonify(error="Directorul arhivei .gemx nu este disponibil"), 500

    # Server-generated name (from the person's name) -> no path traversal risk.
    new_name = generate_gemx_name(person["nume"], garment, archive)
    upload_file.save(os.path.join(archive, new_name))

    # Update the DB to point at the new file. The previously associated file is
    # intentionally left in place (not deleted).
    updated = update_person(con, person_id, {field: new_name})
    con.commit()
    return jsonify(person=updated, filename=new_name, garment=garment), 201
