import pytest
from httpx import AsyncClient
from tests.conftest import auth_header


@pytest.mark.asyncio
async def test_list_seats(client: AsyncClient, auth_token_organizer):
    # Create event
    create_resp = await client.post(
        "/events/",
        headers=auth_header(auth_token_organizer),
        json={
            "title": "Seat Test Event",
            "venue": "Venue",
            "date": "2026-08-01T10:00:00",
            "total_seats": 15,
        },
    )
    event_id = create_resp.json()["id"]

    response = await client.get(f"/events/{event_id}/seats")
    assert response.status_code == 200
    seats = response.json()
    assert len(seats) == 15
    assert seats[0]["status"] == "available"


@pytest.mark.asyncio
async def test_lock_seats(client: AsyncClient, auth_token_organizer, auth_token_customer):
    # Create event
    create_resp = await client.post(
        "/events/",
        headers=auth_header(auth_token_organizer),
        json={
            "title": "Lock Seat Event",
            "venue": "Venue",
            "date": "2026-08-01T10:00:00",
            "total_seats": 10,
        },
    )
    event_id = create_resp.json()["id"]

    # Lock seats
    response = await client.post(
        f"/events/{event_id}/seats/lock",
        headers=auth_header(auth_token_customer),
        json={"seat_numbers": ["A1", "A2"]},
    )
    assert response.status_code == 200
    locked = response.json()
    assert len(locked) == 2
    assert all(s["status"] == "locked" for s in locked)
