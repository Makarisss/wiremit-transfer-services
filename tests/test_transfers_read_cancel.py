def test_get_transfer_found(client):
    response = client.get("/transfers/3")
    assert response.status_code == 200
    data = response.get_json()
    assert data["id"] == 3
    assert data["status"] == "PENDING"
    assert data["amount"] == "200.00"
    assert data["fee"] == "6.00"
    assert data["total"] == "206.00"


def test_get_transfer_not_found(client):
    response = client.get("/transfers/999")
    assert response.status_code == 404
    assert "error" in response.get_json()


def test_get_transfer_huge_id_is_404_not_500(client):
    assert client.get("/transfers/99999999999999999999999").status_code == 404


def test_unknown_url_returns_json_error(client):
    response = client.get("/transfers/abc")
    assert response.status_code == 404
    assert response.get_json() == {"error": "Not found"}


def test_cancel_pending_transfer(client):
    response = client.patch("/transfers/3/cancel")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "CANCELLED"
    assert data["amount"] == "200.00" 
    assert client.get("/transfers/3").get_json()["status"] == "CANCELLED"


def test_cancel_twice_returns_409(client):
    assert client.patch("/transfers/3/cancel").status_code == 200
    response = client.patch("/transfers/3/cancel")
    assert response.status_code == 409
    assert "CANCELLED" in response.get_json()["error"]


def test_cancel_paid_transfer_returns_409_and_keeps_status(client):
    response = client.patch("/transfers/1/cancel") 
    assert response.status_code == 409
    assert client.get("/transfers/1").get_json()["status"] == "PAID"


def test_cancel_unknown_transfer_returns_404(client):
    assert client.patch("/transfers/999/cancel").status_code == 404


def test_cancel_with_wrong_method_returns_405(client):
    assert client.get("/transfers/3/cancel").status_code == 405


def test_list_customer_transfers_newest_first(client):
    response = client.get("/customers/1/transfers")
    assert response.status_code == 200
    data = response.get_json()
    assert data["customerId"] == 1
    assert [t["id"] for t in data["transfers"]] == [3, 4, 2, 1]


def test_list_filter_by_status(client):
    data = client.get("/customers/1/transfers?status=PENDING").get_json()
    assert [t["id"] for t in data["transfers"]] == [3]


def test_list_filter_is_case_insensitive(client):
    data = client.get("/customers/1/transfers?status=paid").get_json()
    assert {t["status"] for t in data["transfers"]} == {"PAID"}


def test_list_invalid_status_returns_400(client):
    response = client.get("/customers/1/transfers?status=BOGUS")
    assert response.status_code == 400
    assert "status" in response.get_json()["error"]


def test_list_only_returns_this_customers_transfers(client):
    data = client.get("/customers/2/transfers").get_json()
    assert len(data["transfers"]) == 3
    assert all(t["customerId"] == 2 for t in data["transfers"])


def test_list_customer_with_no_transfers_is_empty_list(client):
    response = client.get("/customers/4/transfers") 
    assert response.status_code == 200
    assert response.get_json()["transfers"] == []


def test_list_unknown_customer_returns_404(client):
    assert client.get("/customers/999/transfers").status_code == 404


def test_new_transfer_appears_first_in_list(client):
    new_id = client.post(
        "/transfers", json={"customerId": 1, "recipientId": 1, "amount": 50}
    ).get_json()["id"]
    data = client.get("/customers/1/transfers").get_json()
    assert data["transfers"][0]["id"] == new_id