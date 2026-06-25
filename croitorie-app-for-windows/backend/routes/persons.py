"""CRUD, search and CSV import for reference persons."""
import csv
import io
import sqlite3

from flask import Blueprint, Response, jsonify, request

from backend.db import (
    delete_person,
    get_db,
    get_person,
    insert_person,
    list_persons,
    update_person,
    upsert_person,
)
from backend.fields import PERSON_COLUMNS
from backend.parsing import sniff_csv
from backend.validation import BadField, clean_payload

bp = Blueprint("persons", __name__, url_prefix="/api/persons")


@bp.get("")
def api_list():
    con = get_db()
    return jsonify(persons=list_persons(con, request.args.get("q")))


@bp.get("/template")
def api_template():
    """Downloadable CSV template (header row only) for bulk import."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=";")
    writer.writerow(PERSON_COLUMNS)
    csv_text = "﻿" + buffer.getvalue()  # BOM so Excel detects UTF-8
    return Response(
        csv_text,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=sablon_import.csv"},
    )


@bp.get("/<int:person_id>")
def api_get(person_id):
    con = get_db()
    person = get_person(con, person_id)
    if not person:
        return jsonify(error="Persoana nu a fost găsită"), 404
    return jsonify(person)


@bp.post("")
def api_create():
    try:
        data = clean_payload(request.get_json(force=True, silent=True) or {})
    except BadField as exc:
        return jsonify(error=f"Valoare numerică invalidă pentru '{exc.field}'", field=exc.field), 400
    if not data.get("nume"):
        return jsonify(error="Câmpul 'nume' este obligatoriu", field="nume"), 400

    con = get_db()
    try:
        person = insert_person(con, data)
        con.commit()
    except sqlite3.IntegrityError:
        return jsonify(error="Există deja o persoană cu acest nume", field="nume"), 409
    return jsonify(person), 201


@bp.put("/<int:person_id>")
def api_update(person_id):
    con = get_db()
    if not get_person(con, person_id):
        return jsonify(error="Persoana nu a fost găsită"), 404
    try:
        data = clean_payload(request.get_json(force=True, silent=True) or {})
    except BadField as exc:
        return jsonify(error=f"Valoare numerică invalidă pentru '{exc.field}'", field=exc.field), 400
    if "nume" in data and not data["nume"]:
        return jsonify(error="Câmpul 'nume' nu poate fi gol", field="nume"), 400

    try:
        person = update_person(con, person_id, data)
        con.commit()
    except sqlite3.IntegrityError:
        return jsonify(error="Există deja o persoană cu acest nume", field="nume"), 409
    return jsonify(person)


@bp.delete("/<int:person_id>")
def api_delete(person_id):
    con = get_db()
    if not delete_person(con, person_id):
        return jsonify(error="Persoana nu a fost găsită"), 404
    con.commit()
    return jsonify(deleted=True)


def _import_csv(con, raw_bytes):
    """Import a CSV whose header row uses the field keys (nume, bust, ...)."""
    text, delimiter = sniff_csv(raw_bytes)
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)

    inserted = updated = 0
    errors = []
    for line_no, row in enumerate(reader, start=2):  # row 1 is the header
        clean_row = {(k.strip() if k else k): v for k, v in row.items() if k}
        try:
            data = clean_payload(clean_row)
        except BadField as exc:
            errors.append({"row": line_no, "message": f"valoare invalidă pentru '{exc.field}'"})
            continue
        if not data.get("nume"):
            errors.append({"row": line_no, "message": "lipsește 'nume'"})
            continue
        if upsert_person(con, data) == "insert":
            inserted += 1
        else:
            updated += 1
    con.commit()
    return {"inserted": inserted, "updated": updated, "errors": errors}


@bp.post("/import")
def api_import():
    if "file" not in request.files or not request.files["file"].filename:
        return jsonify(error="Lipsește fișierul CSV"), 400
    raw = request.files["file"].read()
    return jsonify(_import_csv(get_db(), raw))
