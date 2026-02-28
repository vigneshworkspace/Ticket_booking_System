import pytest
from httpx import AsyncClient
from tests.conftest import auth_header


@pytest.mark.asyncio
async def test_create_event(client: AsyncClient, auth_token_organizer):
    response = await client.post(
        "/events/",
        headers=auth_header(auth_token_organizer),
        json={
            "title": "Music Concert",
            "description": "A great concert",
            "venue": "Chennai Arena",
            "date": "2026-05-10T18:00:00",
            "total_seats": 20,
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Music Concert"
    assert data["total_seats"] == 20
    assert data["available_seats"] == 20


@pytest.mark.asyncio
async def test_list_events(client: AsyncClient, auth_token_organizer):
    # Create an event first
    await client.post(
        "/events/",
        headers=auth_header(auth_token_organizer),
        json={
            "title": "Test Event",
            "venue": "Test Venue",
            "date": "2026-06-01T10:00:00",
            "total_seats": 10,
        },
    )
    response = await client.get("/events/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_get_event(client: AsyncClient, auth_token_organizer):
    create_resp = await client.post(
        "/events/",
        headers=auth_header(auth_token_organizer),
        json={
            "title": "Get Event Test",
            "venue": "Venue",
            "date": "2026-07-01T10:00:00",
            "total_seats": 5,
        },
    )
    event_id = create_resp.json()["id"]
    response = await client.get(f"/events/{event_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Get Event Test"


@pytest.mark.asyncio
async def test_customer_cannot_create_event(client: AsyncClient, auth_token_customer):
    response = await client.post(
        "/events/",
        headers=auth_header(auth_token_customer),
        json={
            "title": "Should Fail",
            "venue": "Venue",
            "date": "2026-07-01T10:00:00",
            "total_seats": 5,
        },
    )
    assert response.status_code == 403
