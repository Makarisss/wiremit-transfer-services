import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    # Each test gets its own fresh database with the sample data.
    return create_app({"DATABASE_PATH": str(tmp_path / "test.db"), "TESTING": True})


@pytest.fixture
def client(app):
    return app.test_client()