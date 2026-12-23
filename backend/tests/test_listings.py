import pytest

from app.models.category import Category
from tests.helpers import register_user


@pytest.fixture
def category(db_session) -> Category:
    cat = Category(name="Furniture", slug="furniture")
    db_session.add(cat)
    db_session.commit()
    db_session.refresh(cat)
    return cat


def _create_listing(client, category_id, **overrides):
    payload = {
        "title": "Couch",
        "description": "A comfy couch",
        "price": "100.00",
        "category_id": category_id,
        "location_label": "Austin, TX",
    }
    payload.update(overrides)
    return client.post("/api/listings", json=payload)


def test_create_listing_requires_auth(client, category):
    response = _create_listing(client, category.id)
    assert response.status_code == 401


def test_create_listing_success(client, category):
    register_user(client, "seller@example.com")
    response = _create_listing(client, category.id)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Couch"
    assert data["status"] == "active"
    assert data["category"]["slug"] == "furniture"
    assert data["seller"]["display_name"] == "Test User"


def test_browse_filters_by_category(client, db_session, category):
    other_category = Category(name="Electronics", slug="electronics")
    db_session.add(other_category)
    db_session.commit()
    db_session.refresh(other_category)

    register_user(client, "seller@example.com")
    _create_listing(client, category.id, title="Couch")
    _create_listing(client, other_category.id, title="Laptop")

    response = client.get(f"/api/listings?category_id={category.id}")
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["title"] == "Couch"


def test_browse_text_search(client, category):
    register_user(client, "seller@example.com")
    _create_listing(client, category.id, title="Couch")
    _create_listing(client, category.id, title="Laptop")

    response = client.get("/api/listings?q=lap")
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["title"] == "Laptop"


def test_update_listing_owner_only(client, make_client, category):
    register_user(client, "seller@example.com")
    listing = _create_listing(client, category.id).json()

    buyer_client = make_client()
    register_user(buyer_client, "buyer@example.com")
    response = buyer_client.patch(f"/api/listings/{listing['id']}", json={"price": "1.00"})
    assert response.status_code == 403

    response = client.patch(f"/api/listings/{listing['id']}", json={"status": "sold"})
    assert response.status_code == 200
    assert response.json()["status"] == "sold"


def test_delete_listing_soft_deletes(client, category):
    register_user(client, "seller@example.com")
    listing = _create_listing(client, category.id).json()

    response = client.delete(f"/api/listings/{listing['id']}")
    assert response.status_code == 204

    response = client.get(f"/api/listings/{listing['id']}")
    assert response.status_code == 404


def test_sold_listing_hidden_from_public_browse(client, category):
    register_user(client, "seller@example.com")
    listing = _create_listing(client, category.id).json()
    client.patch(f"/api/listings/{listing['id']}", json={"status": "sold"})

    response = client.get("/api/listings")
    assert response.json()["total"] == 0
