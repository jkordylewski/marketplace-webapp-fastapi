from fastapi.testclient import TestClient


def register_user(client: TestClient, email: str, display_name: str = "Test User") -> dict:
    """Registers a user and returns the response JSON. The TestClient's
    cookie jar then carries the resulting auth cookie on later requests
    made with this same client instance.
    """
    response = client.post(
        "/api/auth/register",
        json={"email": email, "password": "supersecret1", "display_name": display_name},
    )
    assert response.status_code == 201, response.text
    return response.json()
