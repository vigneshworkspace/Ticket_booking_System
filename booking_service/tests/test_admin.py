import pytest


@pytest.mark.asyncio
async def test_admin_reports(client, admin_headers):
    response = await client.get("/admin/reports", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert "total_events" in data
    assert "total_bookings" in data
    assert "total_revenue" in data


@pytest.mark.asyncio
async def test_customer_cannot_access_reports(client, customer_headers):
    response = await client.get("/admin/reports", headers=customer_headers)
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_reports_unauthorized(client):
    response = await client.get("/admin/reports")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_reports_with_data(client, admin_headers, customer_headers, event_with_seats):
    await client.post("/bookings/", json={
        "event_id": event_with_seats["id"],
        "seat_numbers": ["A1", "A2"],
    }, headers=customer_headers)

    response = await client.get("/admin/reports", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total_events"] >= 1
    assert data["total_bookings"] >= 1
