import pytest

from app.models.category import Category
from tests.helpers import register_user


@pytest.fixture
def listing(client, db_session):
    category = Category(name="Furniture", slug="furniture")
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)

    register_user(client, "seller@example.com", "Seller Sam")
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


def test_message_seller_creates_and_reuses_conversation(make_client, listing):
    buyer = make_client()
    register_user(buyer, "buyer@example.com", "Buyer Bob")

    first = buyer.post(f"/api/listings/{listing['id']}/messages", json={"body": "Available?"})
    assert first.status_code == 201
    conversation_id = first.json()["conversation_id"]

    second = buyer.post(f"/api/listings/{listing['id']}/messages", json={"body": "Still there?"})
    assert second.status_code == 201
    assert second.json()["conversation_id"] == conversation_id


def test_cannot_message_own_listing(client, listing):
    response = client.post(f"/api/listings/{listing['id']}/messages", json={"body": "hi"})
    assert response.status_code == 400


def test_non_participant_cannot_view_conversation(make_client, listing):
    buyer = make_client()
    register_user(buyer, "buyer@example.com")
    conversation_id = buyer.post(
        f"/api/listings/{listing['id']}/messages", json={"body": "hi"}
    ).json()["conversation_id"]

    stranger = make_client()
    register_user(stranger, "stranger@example.com")
    response = stranger.get(f"/api/conversations/{conversation_id}")
    assert response.status_code == 403


def test_opening_conversation_marks_messages_read(client, make_client, listing):
    buyer = make_client()
    register_user(buyer, "buyer@example.com")
    conversation_id = buyer.post(
        f"/api/listings/{listing['id']}/messages", json={"body": "hi"}
    ).json()["conversation_id"]

    # seller (the `client` fixture, since it created the listing) hasn't
    # opened the conversation yet.
    summary_before = client.get("/api/conversations").json()[0]
    assert summary_before["unread_count"] == 1

    client.get(f"/api/conversations/{conversation_id}")

    summary_after = client.get("/api/conversations").json()[0]
    assert summary_after["unread_count"] == 0


def test_seller_reply_increments_buyer_unread(client, make_client, listing):
    buyer = make_client()
    register_user(buyer, "buyer@example.com")
    conversation_id = buyer.post(
        f"/api/listings/{listing['id']}/messages", json={"body": "hi"}
    ).json()["conversation_id"]

    client.post(f"/api/conversations/{conversation_id}/messages", json={"body": "yes!"})

    summary = buyer.get("/api/conversations").json()[0]
    assert summary["unread_count"] == 1
