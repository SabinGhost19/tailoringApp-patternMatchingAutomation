"""Nearest-neighbour matching endpoint."""
from flask import Blueprint, jsonify, request

from backend.db import get_db, list_persons
from backend.matching import VESTON_FEATURES, PANTS_FEATURES, match
from backend.parsing import coerce_float

bp = Blueprint("match", __name__, url_prefix="/api")


def _garment_block(rows, query, features, file_key, empty_note):
    outcome = match(rows, query, features, file_key)
    block = {
        "feature_set": features,
        "used_features": outcome["used_features"],
        "results": outcome["results"],
    }
    if not outcome["used_features"]:
        block["note"] = empty_note
    return block


@bp.post("/match")
def api_match():
    body = request.get_json(force=True, silent=True) or {}
    measurements = body.get("measurements", body)

    query = {}
    for key, value in measurements.items():
        if value in ("", None):
            continue
        number = coerce_float(value)
        if number is not None:
            query[key] = number

    con = get_db()
    rows = list_persons(con)

    response = {
        "veston": _garment_block(
            rows, query, VESTON_FEATURES, "jacket_file",
            "Introduceți cel puțin o măsurătoare de veston.",
        ),
        "pantaloni": _garment_block(
            rows, query, PANTS_FEATURES, "pants_file",
            "Introduceți cel puțin o măsurătoare de pantaloni.",
        ),
        "query_used": query,
    }
    if not rows:
        response["warning"] = "Baza de date de referință este goală."
    return jsonify(response)
