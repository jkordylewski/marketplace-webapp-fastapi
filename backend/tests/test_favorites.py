import pytest

from app.models.category import Category
from tests.helpers import register_user


@pytest.fixture
def listing(client, db_session):
    category = Category(name="Furniture", slug="furniture")
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)

    register_user(client, "seller@example.com")
    response = client.post(
        "/api/listings",
        json={
            "title": "Couch",
            "description": "A comfy couch",
            "price": "100.00",
            "category_id": category.id,
            "location_label": "Austin, TX",
        },
    )
    return response.json()


def test_favorite_idempotent(make_client, listing):
    buyer = make_client()
    register_user(buyer, "buyer@example.com")

    assert buyer.post(f"/api/favorites/{listing['id']}").status_code == 204
    assert buyer.post(f"/api/favorites/{listing['id']}").status_code == 204  # no-op, not an error

    favorites = buyer.get("/api/favorites").json()
    assert favorites["total"] == 1
    assert favorites["items"][0]["id"] == listing["id"]


def test_unfavorite_idempotent(make_client, listing):
    buyer = make_client()
    register_user(buyer, "buyer@example.com")
    buyer.post(f"/api/favorites/{listing['id']}")

    assert buyer.delete(f"/api/favorites/{listing['id']}").status_code == 204
    assert buyer.delete(f"/api/favorites/{listing['id']}").status_code == 204  # no-op

    favorites = buyer.get("/api/favorites").json()
    assert favorites["total"] == 0
