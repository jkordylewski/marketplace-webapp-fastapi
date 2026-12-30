import pytest

from app.api.routes.listings import MAX_IMAGES_PER_LISTING
from app.models.category import Category
from tests.helpers import register_user


@pytest.fixture
def category(db_session) -> Category:
    cat = Category(name="Furniture", slug="furniture")
    db_session.add(cat)
    db_session.commit()
    db_session.refresh(cat)
    return cat


def _create_listing(client, category_id) -> int:
    response = client.post(
        "/api/listings",
        json={
            "title": "Couch",
            "description": "A comfy couch",
            "price": "100.00",
            "category_id": category_id,
            "location_label": "Austin, TX",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def _upload(client, listing_id, content_type="image/jpeg", data=b"fake image bytes"):
    return client.post(
        f"/api/listings/{listing_id}/images",
        files={"file": ("photo.jpg", data, content_type)},
    )


def test_upload_image_requires_auth(client, category):
    register_user(client, "seller@example.com")
    listing_id = _create_listing(client, category.id)
    client.cookies.clear()

    response = _upload(client, listing_id)
    assert response.status_code == 401


def test_upload_image_success(client, category):
    register_user(client, "seller@example.com")
    listing_id = _create_listing(client, category.id)

    response = _upload(client, listing_id)
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["position"] == 0
    assert data["url"].startswith("https://fake-bucket.example.com/")

    listing = client.get(f"/api/listings/{listing_id}").json()
    assert len(listing["images"]) == 1


def test_upload_image_not_owner(client, make_client, category):
    register_user(client, "seller@example.com")
    listing_id = _create_listing(client, category.id)

    other = make_client()
    register_user(other, "buyer@example.com")
    response = _upload(other, listing_id)
    assert response.status_code == 403


def test_upload_image_rejects_bad_content_type(client, category):
    register_user(client, "seller@example.com")
    listing_id = _create_listing(client, category.id)

    response = _upload(client, listing_id, content_type="text/plain")
    assert response.status_code == 422


def test_upload_image_enforces_max_count(client, category):
    register_user(client, "seller@example.com")
    listing_id = _create_listing(client, category.id)

    for _ in range(MAX_IMAGES_PER_LISTING):
        assert _upload(client, listing_id).status_code == 201

    response = _upload(client, listing_id)
    assert response.status_code == 400


def test_delete_image_success(client, category):
    register_user(client, "seller@example.com")
    listing_id = _create_listing(client, category.id)
    image_id = _upload(client, listing_id).json()["id"]

    response = client.delete(f"/api/listings/{listing_id}/images/{image_id}")
    assert response.status_code == 204

    listing = client.get(f"/api/listings/{listing_id}").json()
    assert listing["images"] == []


def test_delete_image_not_owner(client, make_client, category):
    register_user(client, "seller@example.com")
    listing_id = _create_listing(client, category.id)
    image_id = _upload(client, listing_id).json()["id"]

    other = make_client()
    register_user(other, "buyer@example.com")
    response = other.delete(f"/api/listings/{listing_id}/images/{image_id}")
    assert response.status_code == 403


def test_delete_image_not_found(client, category):
    register_user(client, "seller@example.com")
    listing_id = _create_listing(client, category.id)

    response = client.delete(f"/api/listings/{listing_id}/images/999999")
    assert response.status_code == 404
