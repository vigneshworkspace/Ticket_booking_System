import pytest


@pytest.mark.asyncio
async def test_register_user(client):
    response = await client.post("/auth/register", json={
        "email": "newuser@example.com",
        "password": "Password123!",
        "full_name": "New User",
        "role": "customer",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert data["full_name"] == "New User"
    assert data["role"] == "customer"
    assert "id" in data


@pytest.mark.asyncio
async def test_register_duplicate_email(client, registered_user):
    response = await client.post("/auth/register", json={
        "email": "testuser@example.com",
        "password": "AnotherPass123!",
        "full_name": "Another User",
        "role": "customer",
    })
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_register_invalid_email(client):
    response = await client.post("/auth/register", json={
        "email": "not-an-email",
        "password": "Password123!",
        "full_name": "Bad Email User",
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_organizer(client):
    response = await client.post("/auth/register", json={
        "email": "organizer@example.com",
        "password": "OrgPass123!",
        "full_name": "Organizer",
        "role": "organizer",
    })
    assert response.status_code == 201
    assert response.json()["role"] == "organizer"


@pytest.mark.asyncio
async def test_login_success(client, registered_user):
    response = await client.post("/auth/login", json={
        "email": "testuser@example.com",
        "password": "TestPass123!",
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client, registered_user):
    response = await client.post("/auth/login", json={
        "email": "testuser@example.com",
        "password": "WrongPassword!",
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_user(client):
    response = await client.post("/auth/login", json={
        "email": "nobody@example.com",
        "password": "Password123!",
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "auth_service"
