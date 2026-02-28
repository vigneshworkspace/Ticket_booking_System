import pytest
from httpx import AsyncClient
from tests.conftest import auth_header


@pytest.mark.asyncio
async def test_register_customer(client: AsyncClient):
    response = await client.post(
        "/auth/register",
        json={
            "email": "newuser@test.com",
            "password": "password123",
            "full_name": "New User",
            "role": "customer",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@test.com"
    assert data["role"] == "customer"


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    await client.post(
        "/auth/register",
        json={
            "email": "dup@test.com",
            "password": "password123",
            "full_name": "User One",
            "role": "customer",
        },
    )
    response = await client.post(
        "/auth/register",
        json={
            "email": "dup@test.com",
            "password": "password456",
            "full_name": "User Two",
            "role": "customer",
        },
    )
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient):
    await client.post(
        "/auth/register",
        json={
            "email": "login@test.com",
            "password": "password123",
            "full_name": "Login User",
            "role": "customer",
        },
    )
    response = await client.post(
        "/auth/login",
        json={"email": "login@test.com", "password": "password123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_invalid_password(client: AsyncClient):
    await client.post(
        "/auth/register",
        json={
            "email": "wrong@test.com",
            "password": "password123",
            "full_name": "Wrong Pass",
            "role": "customer",
        },
    )
    response = await client.post(
        "/auth/login",
        json={"email": "wrong@test.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user(client: AsyncClient, auth_token_customer):
    response = await client.get(
        "/users/me", headers=auth_header(auth_token_customer)
    )
    assert response.status_code == 200
    assert response.json()["email"] == "customer@test.com"
