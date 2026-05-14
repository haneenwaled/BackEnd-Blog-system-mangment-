import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.fixture
def test_client():
    return client


# -------- TOKENS FIXTURES (عدليهم بعد أول login حقيقي) --------
@pytest.fixture
def admin_token(test_client):
    response = test_client.post("/auth/login", json={
        "email": "admin@test.com",
        "password": "122"
    })
    return response.json().get("access_token")


@pytest.fixture
def user_token(test_client):
    response = test_client.post("/auth/login", json={
        "email": "user@test.com",
        "password": "123456"
    })
    return response.json().get("access_token")