
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from config import Config
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as test_client:
        yield test_client


def test_home_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200


def test_security_headers(client):
    response = client.get("/")

    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert "Permissions-Policy" in response.headers
    assert "Access-Control-Allow-Origin" not in response.headers


def test_profile_requires_authentication(client):
    response = client.get("/me")

    assert response.status_code == 401
    assert response.json["error"] == "Authentication token is required"


def test_profile_rejects_invalid_token(client):
    response = client.get(
        "/me",
        headers={
            "Authorization": "Bearer invalid.fake.token"
        }
    )

    assert response.status_code == 401
    assert response.json["error"] == "Invalid or expired token"


def test_profile_accepts_valid_token(client):
    payload = {
        "sub": "123",
        "exp": datetime.now(timezone.utc) + timedelta(minutes=5)
    }

    token = jwt.encode(
        payload,
        Config.SECRET_KEY,
        algorithm="HS256"
    )

    response = client.get(
        "/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json["user_id"] == 123

def test_profile_rejects_expired_token(client):
    payload = {
        "sub": "123",
        "exp": datetime.now(timezone.utc) - timedelta(minutes=5)
    }

    token = jwt.encode(
        payload,
        Config.SECRET_KEY,
        algorithm="HS256"
    )

    response = client.get(
        "/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401
    assert response.json["error"] == "Invalid or expired token"

def test_user_cannot_update_another_users_post(client):
    payload = {
        "sub": "4",
        "exp": datetime.now(timezone.utc) + timedelta(minutes=5)
    }

    token = jwt.encode(
        payload,
        Config.SECRET_KEY,
        algorithm="HS256"
    )

    response = client.patch(
        "/posts/1",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "title": "Unauthorized Update Attempt"
        }
    )

    assert response.status_code == 404

def test_not_found_endpoint(client):
    response = client.get("/this-endpoint-does-not-exist")

    assert response.status_code == 404
    assert response.json["error"] == "Resource not found"


def test_method_not_allowed(client):
    response = client.put("/health")

    assert response.status_code == 405
    assert response.json["error"] == "HTTP method not allowed"