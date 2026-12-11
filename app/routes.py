import sqlite3
from decimal import Decimal

from flask import Blueprint, jsonify, request

from .db import get_db
from .fees import calculate_fee, to_cents
from .validation import ValidationError, validate_create_transfer

bp = Blueprint("api", __name__)

def error(message, status):
    """Every error uses the same shape: {"error": "..."}."""
    return jsonify(error=message), status


def cents_to_str(cents):
    return f"{Decimal(cents) / 100:.2f}"


def transfer_to_dict(row):
    return {
        "id": row["id"],
        "customerId": row["customer_id"],
        "recipientId": row["recipient_id"],
        "amount": cents_to_str(row["amount_cents"]),
        "fee": cents_to_str(row["fee_cents"]),
        "total": cents_to_str(row["total_cents"]),
        "status": row["status"],
        "createdAt": row["created_at"],
    }


@bp.get("/health")
def health():
    try:
        get_db().execute("SELECT 1").fetchone()
    except sqlite3.Error:
        return error("Database unavailable", 503)
    return jsonify(status="ok")


@bp.post("/transfers")
def create_transfer():
    payload = request.get_json(silent=True)
    try:
        customer_id, recipient_id, amount = validate_create_transfer(payload)
    except ValidationError as exc:
        return error(str(exc), 400)

    db = get_db()

    customer = db.execute(
        "SELECT id FROM customers WHERE id = ?", (customer_id,)
    ).fetchone()
    if customer is None:
        return error("Customer does not exist", 400)

    recipient = db.execute(
        "SELECT id FROM recipients WHERE id = ? AND customer_id = ?",
        (recipient_id, customer_id),
    ).fetchone()
    if recipient is None:
        return error("Recipient does not exist or does not belong to this customer", 400)

    fee = calculate_fee(amount)
    total = amount + fee

    cursor = db.execute(
        """INSERT INTO transfers
           (customer_id, recipient_id, amount_cents, fee_cents, total_cents, status)
           VALUES (?, ?, ?, ?, ?, 'PENDING')""",
        (customer_id, recipient_id, to_cents(amount), to_cents(fee), to_cents(total)),
    )
    db.commit()

    row = db.execute(
        "SELECT * FROM transfers WHERE id = ?", (cursor.lastrowid,)
    ).fetchone()
    return jsonify(transfer_to_dict(row)), 201