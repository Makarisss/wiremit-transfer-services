import sqlite3
from pathlib import Path

from flask import current_app, g

DB_DIR = Path(__file__).resolve().parent.parent / "db"


def get_db():
    """One connection per request, created on first use."""
    if "db" not in g:
        conn = sqlite3.connect(current_app.config["DATABASE_PATH"])
        conn.row_factory = sqlite3.Row            
        conn.execute("PRAGMA foreign_keys = ON")  # SQLite ignores foreign keys unless told otherwise
        g.db = conn
    return g.db


def close_db(error=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db(path, with_sample_data=True):
    """Create the database file from schema.sql (and sample_data.sql)."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    try:
        conn.executescript((DB_DIR / "schema.sql").read_text(encoding="utf-8"))
        if with_sample_data:
            conn.executescript((DB_DIR / "sample_data.sql").read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()