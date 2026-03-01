import pytest


@pytest.mark.asyncio
async def test_get_current_user_profile(client, auth_headers):
    response = await client.get("/users/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "testuser@example.com"
    assert data["full_name"] == "Test User"
    assert data["role"] == "customer"


@pytest.mark.asyncio
async def test_get_profile_no_token(client):
    response = await client.get("/users/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_update_user_profile(client, auth_headers):
    response = await client.put("/users/me", json={
        "full_name": "Updated Name",
    }, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["full_name"] == "Updated Name"


@pytest.mark.asyncio
async def test_update_user_email(client, auth_headers):
    response = await client.put("/users/me", json={
        "email": "updated@example.com",
    }, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["email"] == "updated@example.com"


@pytest.mark.asyncio
async def test_admin_list_users(client, admin_headers, registered_user):
    response = await client.get("/users/", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2


@pytest.mark.asyncio
async def test_customer_cannot_list_users(client, auth_headers):
    response = await client.get("/users/", headers=auth_headers)
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_admin_delete_user(client, admin_headers, registered_user):
    user_id = registered_user["id"]
    response = await client.delete(f"/users/{user_id}", headers=admin_headers)
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_customer_cannot_delete_user(client, auth_headers, admin_user):
    user_id = admin_user["id"]
    response = await client.delete(f"/users/{user_id}", headers=auth_headers)
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_delete_nonexistent_user(client, admin_headers):
    response = await client.delete(
        "/users/00000000-0000-0000-0000-000000000000", headers=admin_headers
    )
    assert response.status_code == 404
