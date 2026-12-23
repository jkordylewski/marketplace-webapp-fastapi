from tests.helpers import register_user


def test_register_creates_user(client):
    data = register_user(client, "alice@example.com", "Alice")
    assert data["email"] == "alice@example.com"
    assert data["display_name"] == "Alice"
    assert "id" in data


def test_register_duplicate_email_conflicts(client):
    register_user(client, "alice@example.com")
    response = client.post(
        "/api/auth/register",
        json={"email": "alice@example.com", "password": "supersecret1", "display_name": "Alice2"},
    )
    assert response.status_code == 409


def test_me_after_register(client):
    register_user(client, "alice@example.com")
    response = client.get("/api/auth/me")
    assert response.status_code == 200
    assert response.json()["email"] == "alice@example.com"


def test_me_requires_auth(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 401


def test_logout_clears_session(client):
    register_user(client, "alice@example.com")
    assert client.get("/api/auth/me").status_code == 200

    assert client.post("/api/auth/logout").status_code == 204
    assert client.get("/api/auth/me").status_code == 401


def test_login_success(client):
    register_user(client, "alice@example.com")
    client.post("/api/auth/logout")

    response = client.post(
        "/api/auth/login", json={"email": "alice@example.com", "password": "supersecret1"}
    )
    assert response.status_code == 200
    assert client.get("/api/auth/me").status_code == 200


def test_login_wrong_password(client):
    register_user(client, "alice@example.com")
    response = client.post(
        "/api/auth/login", json={"email": "alice@example.com", "password": "wrongpass"}
    )
    assert response.status_code == 401
