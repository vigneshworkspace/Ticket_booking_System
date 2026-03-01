import pytest


@pytest.mark.asyncio
async def test_create_event(client, organizer_headers):
    response = await client.post("/events/", json={
        "title": "Music Fest",
        "description": "A music festival",
        "venue": "Open Ground",
        "date": "2026-07-20T18:00:00Z",
        "total_seats": 10,
    }, headers=organizer_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Music Fest"
    assert data["total_seats"] == 10
    assert data["available_seats"] == 10


@pytest.mark.asyncio
async def test_create_event_unauthorized(client):
    response = await client.post("/events/", json={
        "title": "Unauthorized Event",
        "venue": "Nowhere",
        "date": "2026-07-20T18:00:00Z",
        "total_seats": 10,
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_customer_cannot_create_event(client, customer_headers):
    response = await client.post("/events/", json={
        "title": "Customer Event",
        "venue": "Nowhere",
        "date": "2026-07-20T18:00:00Z",
        "total_seats": 10,
    }, headers=customer_headers)
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_list_events(client, created_event):
    response = await client.get("/events/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_get_event_by_id(client, created_event):
    event_id = created_event["id"]
    response = await client.get(f"/events/{event_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Test Concert"


@pytest.mark.asyncio
async def test_get_nonexistent_event(client):
    response = await client.get("/events/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_event(client, created_event, organizer_headers):
    event_id = created_event["id"]
    response = await client.put(f"/events/{event_id}", json={
        "title": "Updated Concert",
    }, headers=organizer_headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Updated Concert"


@pytest.mark.asyncio
async def test_delete_event(client, organizer_headers):
    create_resp = await client.post("/events/", json={
        "title": "To Delete",
        "venue": "Trash Can",
        "date": "2026-12-01T10:00:00Z",
        "total_seats": 2,
    }, headers=organizer_headers)
    event_id = create_resp.json()["id"]

    response = await client.delete(f"/events/{event_id}", headers=organizer_headers)
    assert response.status_code == 204

    get_resp = await client.get(f"/events/{event_id}")
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/")
    assert response.status_code == 200
    assert response.json()["service"] == "event_service"
