def test_health_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_health_fails_when_database_unreachable(app, tmp_path):
    app.config["DATABASE_PATH"] = str(tmp_path)
    response = app.test_client().get("/health")
    assert response.status_code == 503
    assert "error" in response.get_json()