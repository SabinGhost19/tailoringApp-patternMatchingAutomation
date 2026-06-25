"""Thin SQLite data-access layer (stdlib sqlite3, no ORM).

Helper functions take a connection and return plain dicts, so they are reusable
from Flask request handlers, the seed script and tests alike.
"""
import os
import sqlite3
import sys

from flask import current_app, g

from backend.fields import PERSON_COLUMNS
from backend.parsing import norm_key

# When packaged with PyInstaller, schema.sql is bundled under _MEIPASS/backend/.
_MEIPASS = getattr(sys, "_MEIPASS", None)
_SCHEMA_PATH = (
    os.path.join(_MEIPASS, "backend", "schema.sql")
    if _MEIPASS
    else os.path.join(os.path.dirname(__file__), "schema.sql")
)


# --- connection management -------------------------------------------------

def connect(path):
    """Open a connection with dict-like rows and foreign keys enabled."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def init_schema(con):
    with open(_SCHEMA_PATH, encoding="utf-8") as fh:
        con.executescript(fh.read())
    con.commit()


def get_db():
    """Request-scoped connection (Flask)."""
    if "db" not in g:
        g.db = connect(current_app.config["DB_PATH"])
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app):
    app.teardown_appcontext(close_db)
    con = connect(app.config["DB_PATH"])
    try:
        init_schema(con)
    finally:
        con.close()


# --- CRUD helpers ----------------------------------------------------------

def list_persons(con, query=None):
    rows = [dict(r) for r in con.execute("SELECT * FROM persons ORDER BY nume").fetchall()]
    if query:
        needle = norm_key(query)
        rows = [r for r in rows if needle in norm_key(r["nume"])]
    return rows


def get_person(con, person_id):
    row = con.execute("SELECT * FROM persons WHERE id = ?", (person_id,)).fetchone()
    return dict(row) if row else None


def find_by_nume(con, nume):
    if nume is None:
        return None
    row = con.execute("SELECT * FROM persons WHERE nume = ?", (nume,)).fetchone()
    return dict(row) if row else None


def insert_person(con, data):
    columns = [c for c in PERSON_COLUMNS if c in data]
    placeholders = ", ".join("?" for _ in columns)
    sql = f"INSERT INTO persons ({', '.join(columns)}) VALUES ({placeholders})"
    cursor = con.execute(sql, [data[c] for c in columns])
    return get_person(con, cursor.lastrowid)


def update_person(con, person_id, data):
    columns = [c for c in PERSON_COLUMNS if c in data]
    if columns:
        assignments = ", ".join(f"{c} = ?" for c in columns)
        sql = f"UPDATE persons SET {assignments}, updated_at = datetime('now') WHERE id = ?"
        con.execute(sql, [data[c] for c in columns] + [person_id])
    return get_person(con, person_id)


def delete_person(con, person_id):
    cursor = con.execute("DELETE FROM persons WHERE id = ?", (person_id,))
    return cursor.rowcount > 0


def upsert_person(con, data):
    """Insert by name, or update the existing row with that name.

    Returns "insert" or "update".
    """
    existing = find_by_nume(con, data.get("nume"))
    if existing:
        update_person(con, existing["id"], data)
        return "update"
    insert_person(con, data)
    return "insert"


def count_persons(con):
    return con.execute("SELECT COUNT(*) FROM persons").fetchone()[0]
