import pytest


@pytest.mark.asyncio
async def test_create_booking(client, customer_headers, event_with_seats):
    response = await client.post("/bookings/", json={
        "event_id": event_with_seats["id"],
        "seat_numbers": ["A1", "A2"],
    }, headers=customer_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "pending"
    assert data["event_id"] == event_with_seats["id"]
    assert set(data["seat_numbers"]) == {"A1", "A2"}


@pytest.mark.asyncio
async def test_create_booking_unauthorized(client, event_with_seats):
    response = await client.post("/bookings/", json={
        "event_id": event_with_seats["id"],
        "seat_numbers": ["A1"],
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_booking_nonexistent_event(client, customer_headers):
    response = await client.post("/bookings/", json={
        "event_id": "00000000-0000-0000-0000-000000000000",
        "seat_numbers": ["A1"],
    }, headers=customer_headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_user_bookings(client, customer_headers, event_with_seats):
    await client.post("/bookings/", json={
        "event_id": event_with_seats["id"],
        "seat_numbers": ["A1"],
    }, headers=customer_headers)

    response = await client.get("/bookings/", headers=customer_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_get_booking_by_id(client, customer_headers, event_with_seats):
    create_resp = await client.post("/bookings/", json={
        "event_id": event_with_seats["id"],
        "seat_numbers": ["A3"],
    }, headers=customer_headers)
    booking_id = create_resp.json()["id"]

    response = await client.get(f"/bookings/{booking_id}", headers=customer_headers)
    assert response.status_code == 200
    assert response.json()["id"] == booking_id


@pytest.mark.asyncio
async def test_confirm_booking(client, customer_headers, event_with_seats):
    create_resp = await client.post("/bookings/", json={
        "event_id": event_with_seats["id"],
        "seat_numbers": ["A4"],
    }, headers=customer_headers)
    booking_id = create_resp.json()["id"]

    response = await client.put(f"/bookings/{booking_id}/confirm", headers=customer_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "confirmed"


@pytest.mark.asyncio
async def test_cancel_booking(client, customer_headers, event_with_seats):
    create_resp = await client.post("/bookings/", json={
        "event_id": event_with_seats["id"],
        "seat_numbers": ["A5"],
    }, headers=customer_headers)
    booking_id = create_resp.json()["id"]

    response = await client.delete(f"/bookings/{booking_id}", headers=customer_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/")
    assert response.status_code == 200
    assert response.json()["service"] == "booking_service"
