import sqlite3
from decimal import Decimal

from flask import Blueprint, jsonify, request

from .db import get_db
from .fees import calculate_fee, to_cents
from .validation import MAX_SQLITE_INT, ValidationError, validate_create_transfer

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

VALID_STATUSES = {"PENDING", "PAID", "FAILED", "CANCELLED"}


def find_transfer(transfer_id):
    # SQLite cannot hold integers above 2 to the power 63-1, so such an id cannot exist.
    if transfer_id > MAX_SQLITE_INT:
        return None
    return get_db().execute(
        "SELECT * FROM transfers WHERE id = ?", (transfer_id,)
    ).fetchone()


@bp.get("/transfers/<int:transfer_id>")
def get_transfer(transfer_id):
    row = find_transfer(transfer_id)
    if row is None:
        return error("Transfer not found", 404)
    return jsonify(transfer_to_dict(row))


@bp.patch("/transfers/<int:transfer_id>/cancel")
def cancel_transfer(transfer_id):
    if find_transfer(transfer_id) is None:
        return error("Transfer not found", 404)

    db = get_db()
    # Only changes the row if it is still PENDING.
    cursor = db.execute(
        "UPDATE transfers SET status = 'CANCELLED' WHERE id = ? AND status = 'PENDING'",
        (transfer_id,),
    )
    db.commit()

    row = find_transfer(transfer_id)
    if cursor.rowcount == 0:
        return error(
            f"Only PENDING transfers can be cancelled (current status: {row['status']})",
            409,
        )
    return jsonify(transfer_to_dict(row))


@bp.get("/customers/<int:customer_id>/transfers")
def list_customer_transfers(customer_id):
    status = request.args.get("status")
    if status is not None:
        status = status.upper()
        if status not in VALID_STATUSES:
            return error(
                "status must be one of: " + ", ".join(sorted(VALID_STATUSES)), 400
            )

    db = get_db()
    if customer_id > MAX_SQLITE_INT or db.execute(
        "SELECT id FROM customers WHERE id = ?", (customer_id,)
    ).fetchone() is None:
        return error("Customer not found", 404)

    sql = "SELECT * FROM transfers WHERE customer_id = ?"
    params = [customer_id]
    if status:
        sql += " AND status = ?"
        params.append(status)
    sql += " ORDER BY created_at DESC, id DESC"

    rows = db.execute(sql, params).fetchall()
    return jsonify(customerId=customer_id, transfers=[transfer_to_dict(r) for r in rows])


@bp.app_errorhandler(404)
def handle_404(exc):
    return error("Not found", 404)


@bp.app_errorhandler(405)
def handle_405(exc):
    return error("Method not allowed", 405)