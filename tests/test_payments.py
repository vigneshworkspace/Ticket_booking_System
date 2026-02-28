import pytest
from httpx import AsyncClient
from tests.conftest import auth_header


@pytest.mark.asyncio
async def test_create_payment(client: AsyncClient, auth_token_organizer, auth_token_customer):
    # Create event
    create_resp = await client.post(
        "/events/",
        headers=auth_header(auth_token_organizer),
        json={
            "title": "Payment Test Event",
            "venue": "Venue",
            "date": "2026-10-01T10:00:00",
            "total_seats": 10,
        },
    )
    event_id = create_resp.json()["id"]

    # Create booking
    booking_resp = await client.post(
        "/bookings/",
        headers=auth_header(auth_token_customer),
        json={"event_id": event_id, "seat_numbers": ["A1"]},
    )
    booking_id = booking_resp.json()["id"]

    # Create payment
    response = await client.post(
        "/payments/",
        headers=auth_header(auth_token_customer),
        json={"booking_id": booking_id, "amount": 500.0},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "success"
    assert data["amount"] == 500.0


@pytest.mark.asyncio
async def test_get_payment(client: AsyncClient, auth_token_organizer, auth_token_customer):
    # Create event
    create_resp = await client.post(
        "/events/",
        headers=auth_header(auth_token_organizer),
        json={
            "title": "Get Payment Event",
            "venue": "Venue",
            "date": "2026-10-15T10:00:00",
            "total_seats": 10,
        },
    )
    event_id = create_resp.json()["id"]

    # Create booking
    booking_resp = await client.post(
        "/bookings/",
        headers=auth_header(auth_token_customer),
        json={"event_id": event_id, "seat_numbers": ["A2"]},
    )
    booking_id = booking_resp.json()["id"]

    # Create payment
    payment_resp = await client.post(
        "/payments/",
        headers=auth_header(auth_token_customer),
        json={"booking_id": booking_id, "amount": 750.0},
    )
    payment_id = payment_resp.json()["id"]

    # Get payment
    response = await client.get(
        f"/payments/{payment_id}",
        headers=auth_header(auth_token_customer),
    )
    assert response.status_code == 200
    assert response.json()["amount"] == 750.0
