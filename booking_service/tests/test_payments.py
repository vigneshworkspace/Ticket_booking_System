import pytest


@pytest.mark.asyncio
async def test_create_payment(client, customer_headers, event_with_seats):
    booking_resp = await client.post("/bookings/", json={
        "event_id": event_with_seats["id"],
        "seat_numbers": ["A1"],
    }, headers=customer_headers)
    booking_id = booking_resp.json()["id"]

    response = await client.post("/payments/", json={
        "booking_id": booking_id,
        "amount": 50.0,
    }, headers=customer_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["booking_id"] == booking_id
    assert data["amount"] == 50.0
    assert data["status"] == "success"


@pytest.mark.asyncio
async def test_create_payment_unauthorized(client, event_with_seats, customer_headers):
    booking_resp = await client.post("/bookings/", json={
        "event_id": event_with_seats["id"],
        "seat_numbers": ["A2"],
    }, headers=customer_headers)
    booking_id = booking_resp.json()["id"]

    response = await client.post("/payments/", json={
        "booking_id": booking_id,
        "amount": 50.0,
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_payment(client, customer_headers, event_with_seats):
    booking_resp = await client.post("/bookings/", json={
        "event_id": event_with_seats["id"],
        "seat_numbers": ["A3"],
    }, headers=customer_headers)
    booking_id = booking_resp.json()["id"]

    pay_resp = await client.post("/payments/", json={
        "booking_id": booking_id,
        "amount": 75.0,
    }, headers=customer_headers)
    payment_id = pay_resp.json()["id"]

    response = await client.get(f"/payments/{payment_id}", headers=customer_headers)
    assert response.status_code == 200
    assert response.json()["amount"] == 75.0


@pytest.mark.asyncio
async def test_payment_nonexistent_booking(client, customer_headers):
    response = await client.post("/payments/", json={
        "booking_id": "00000000-0000-0000-0000-000000000000",
        "amount": 50.0,
    }, headers=customer_headers)
    assert response.status_code == 404
