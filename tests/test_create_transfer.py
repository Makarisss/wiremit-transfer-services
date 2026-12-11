import sqlite3

import pytest


def valid_payload():
    #recipient 1 belongs to customer 1
    return {"customerId": 1, "recipientId": 1, "amount": 100}


def count_transfers(app):
    conn = sqlite3.connect(app.config["DATABASE_PATH"])
    try:
        return conn.execute("SELECT COUNT(*) FROM transfers").fetchone()[0]
    finally:
        conn.close()


def test_create_transfer_success(client):
    response = client.post("/transfers", json=valid_payload())
    assert response.status_code == 201
    data = response.get_json()
    assert data["id"] > 0
    assert data["customerId"] == 1
    assert data["recipientId"] == 1
    assert data["amount"] == "100.00"
    assert data["fee"] == "3.00"
    assert data["total"] == "103.00"
    assert data["status"] == "PENDING"
    assert data["createdAt"]


def test_minimum_fee_is_applied(client):
    payload = valid_payload() | {"amount": "66.67"}
    data = client.post("/transfers", json=payload).get_json()
    assert data["fee"] == "2.00"
    assert data["total"] == "68.67"


@pytest.mark.parametrize(
    "amount, fee, total",
    [(10, "2.00", "12.00"), (1000, "30.00", "1030.00")],
)
def test_amount_boundaries_are_accepted(client, amount, fee, total):
    payload = valid_payload() | {"amount": amount}
    response = client.post("/transfers", json=payload)
    assert response.status_code == 201
    assert response.get_json()["fee"] == fee
    assert response.get_json()["total"] == total


@pytest.mark.parametrize(
    "bad_amount", [9.99, 1000.01, 0, -5, "abc", 10.005, True, None]
)
def test_invalid_amount_is_rejected(client, bad_amount):
    payload = valid_payload() | {"amount": bad_amount}
    response = client.post("/transfers", json=payload)
    assert response.status_code == 400
    assert "amount" in response.get_json()["error"].lower()


@pytest.mark.parametrize("bad_id", ["1", 1.5, -1, True])
def test_invalid_customer_id_is_rejected(client, bad_id):
    payload = valid_payload() | {"customerId": bad_id}
    response = client.post("/transfers", json=payload)
    assert response.status_code == 400
    assert "customerId" in response.get_json()["error"]


@pytest.mark.parametrize("missing", ["customerId", "recipientId", "amount"])
def test_missing_field_is_rejected(client, missing):
    payload = valid_payload()
    del payload[missing]
    response = client.post("/transfers", json=payload)
    assert response.status_code == 400
    assert missing in response.get_json()["error"]


def test_non_json_body_is_rejected(client):
    response = client.post("/transfers", data="not json", content_type="text/plain")
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_unknown_customer_is_rejected(client):
    payload = valid_payload() | {"customerId": 999}
    response = client.post("/transfers", json=payload)
    assert response.status_code == 400
    assert "Customer" in response.get_json()["error"]


def test_recipient_owned_by_another_customer_is_rejected(client):
    # Recipient 3 belongs to customer 2 not customer 1
    payload = valid_payload() | {"recipientId": 3}
    response = client.post("/transfers", json=payload)
    assert response.status_code == 400
    assert "Recipient" in response.get_json()["error"]


def test_unknown_recipient_is_rejected(client):
    payload = valid_payload() | {"recipientId": 999}
    response = client.post("/transfers", json=payload)
    assert response.status_code == 400


def test_invalid_request_saves_nothing(app, client):
    before = count_transfers(app)
    client.post("/transfers", json=valid_payload() | {"amount": 5})
    assert count_transfers(app) == before


def test_transfer_is_stored_in_cents(app, client):
    transfer_id = client.post("/transfers", json=valid_payload()).get_json()["id"]
    conn = sqlite3.connect(app.config["DATABASE_PATH"])
    try:
        row = conn.execute(
            "SELECT amount_cents, fee_cents, total_cents, status FROM transfers WHERE id = ?",
            (transfer_id,),
        ).fetchone()
    finally:
        conn.close()
    assert row == (10000, 300, 10300, "PENDING")