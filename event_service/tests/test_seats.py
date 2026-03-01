import pytest


@pytest.mark.asyncio
async def test_list_seats(client, created_event):
    event_id = created_event["id"]
    response = await client.get(f"/events/{event_id}/seats")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 5
    assert all(s["status"] == "available" for s in data)


@pytest.mark.asyncio
async def test_lock_seats(client, created_event, customer_headers):
    event_id = created_event["id"]
    response = await client.post(f"/events/{event_id}/seats/lock", json={
        "seat_numbers": ["A1", "A2"],
    }, headers=customer_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert all(s["status"] == "locked" for s in data)


@pytest.mark.asyncio
async def test_lock_seats_unauthorized(client, created_event):
    event_id = created_event["id"]
    response = await client.post(f"/events/{event_id}/seats/lock", json={
        "seat_numbers": ["A1"],
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_lock_nonexistent_seats(client, created_event, customer_headers):
    event_id = created_event["id"]
    response = await client.post(f"/events/{event_id}/seats/lock", json={
        "seat_numbers": ["Z99"],
    }, headers=customer_headers)
    assert response.status_code == 404
