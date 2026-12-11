import sqlite3

from flask import Blueprint, jsonify

from .db import get_db

bp = Blueprint("api", __name__)


@bp.get("/health")
def health():
    try:
        get_db().execute("SELECT 1").fetchone()
    except sqlite3.Error:
        return jsonify(error="Database unavailable"), 503
    return jsonify(status="ok")