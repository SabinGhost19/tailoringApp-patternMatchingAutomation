"""Application factory and entry point.

In production a single Flask process serves both the JSON API (under /api) and
the Vite-built Vue SPA (everything else, with index.html fallback for client
routes). Run with:  python -m backend.app
"""
import os

from flask import Flask, jsonify, send_from_directory

from backend.config import Config
from backend.db import count_persons, connect, init_db
from backend.routes import register_blueprints


def create_app(overrides=None):
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    if overrides:
        app.config.update(overrides)

    init_db(app)
    register_blueprints(app)

    static_dir = app.config["STATIC_DIR"]

    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def spa(path):
        # API routes are registered as blueprints and match first (literal
        # /api/* beats the <path:path> converter). This only serves the SPA.
        candidate = os.path.join(static_dir, path)
        if path and os.path.isfile(candidate):
            return send_from_directory(static_dir, path)
        index = os.path.join(static_dir, "index.html")
        if os.path.isfile(index):
            return send_from_directory(static_dir, "index.html")
        return (
            jsonify(error="Frontend-ul nu este construit. Rulează 'npm run build' în frontend/."),
            503,
        )

    return app


app = create_app()


def _auto_seed_if_empty():
    """Convenience: seed from the Excel workbook on first run if the DB is empty."""
    con = connect(Config.DB_PATH)
    try:
        empty = count_persons(con) == 0
    finally:
        con.close()
    if not empty:
        return
    try:
        from backend.seed import seed

        result = seed(Config.DB_PATH)
        print(f"Auto-seed: {result['total']} persoane încărcate din {result['source']}")
    except Exception as exc:  # noqa: BLE001 - best-effort convenience seeding
        print(f"Auto-seed omis ({exc}). Rulează manual: python -m backend.seed")


if __name__ == "__main__":
    _auto_seed_if_empty()
    app.run(host="127.0.0.1", port=5000, debug=True)
