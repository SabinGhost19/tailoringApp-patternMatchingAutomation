"""Metadata / health endpoints."""
from flask import Blueprint, current_app, jsonify

from backend.db import count_persons, get_db
from backend.fields import FIELDS
from backend.matching import VESTON_FEATURES, PANTS_FEATURES

bp = Blueprint("meta", __name__, url_prefix="/api")


@bp.get("/meta/fields")
def api_fields():
    return jsonify(
        fields=FIELDS,
        veston_features=VESTON_FEATURES,
        pantaloni_features=PANTS_FEATURES,
    )


@bp.get("/health")
def api_health():
    con = get_db()
    return jsonify(
        status="ok",
        persons=count_persons(con),
        archive=bool(current_app.config.get("GEMX_ARCHIVE_DIR")),
    )
