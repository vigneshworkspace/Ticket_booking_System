import pytest
from httpx import AsyncClient
from tests.conftest import auth_header


async def _create_event_and_booking(client, org_token, cust_token):
    """Helper to create an event and booking for tests."""
    # Create event
    create_resp = await client.post(
        "/events/",
        headers=auth_header(org_token),
        json={
            "title": "Booking Test Event",
            "venue": "Venue",
            "date": "2026-09-01T10:00:00",
            "total_seats": 10,
        },
    )
    event_id = create_resp.json()["id"]

    # Create booking
    booking_resp = await client.post(
        "/bookings/",
        headers=auth_header(cust_token),
        json={"event_id": event_id, "seat_numbers": ["A1"]},
    )
    return event_id, booking_resp.json()


@pytest.mark.asyncio
async def test_create_booking(client: AsyncClient, auth_token_organizer, auth_token_customer):
    _, booking = await _create_event_and_booking(
        client, auth_token_organizer, auth_token_customer
    )
    assert booking["status"] == "pending"
    assert "A1" in booking["seat_numbers"]


@pytest.mark.asyncio
async def test_confirm_booking(client: AsyncClient, auth_token_organizer, auth_token_customer):
    _, booking = await _create_event_and_booking(
        client, auth_token_organizer, auth_token_customer
    )
    booking_id = booking["id"]

    response = await client.put(
        f"/bookings/{booking_id}/confirm",
        headers=auth_header(auth_token_customer),
    )
    assert response.status_code == 200
    assert response.json()["status"] == "confirmed"


@pytest.mark.asyncio
async def test_cancel_booking(client: AsyncClient, auth_token_organizer, auth_token_customer):
    _, booking = await _create_event_and_booking(
        client, auth_token_organizer, auth_token_customer
    )
    booking_id = booking["id"]

    response = await client.delete(
        f"/bookings/{booking_id}",
        headers=auth_header(auth_token_customer),
    )
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


@pytest.mark.asyncio
async def test_list_bookings(client: AsyncClient, auth_token_organizer, auth_token_customer):
    await _create_event_and_booking(
        client, auth_token_organizer, auth_token_customer
    )
    response = await client.get(
        "/bookings/", headers=auth_header(auth_token_customer)
    )
    assert response.status_code == 200
    assert len(response.json()) >= 1
