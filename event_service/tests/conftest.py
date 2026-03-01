import sys
import os

os.environ["DATABASE_URL"] = "sqlite+aiosqlite://"
os.environ["JWT_SECRET_KEY"] = "test-secret-key"
os.environ["JWT_ALGORITHM"] = "HS256"
os.environ["SEAT_LOCK_TIMEOUT_SECONDS"] = "300"

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

import uuid
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import StaticPool

from database.base import Base

test_engine = create_async_engine(
    "sqlite+aiosqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = async_sessionmaker(bind=test_engine, class_=AsyncSession, expire_on_commit=False)


async def override_get_db():
    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


import database.session as db_module
db_module.engine = test_engine
db_module.AsyncSessionLocal = TestSessionLocal

from database.session import get_db
from core.security import create_access_token, hash_password
from main import app

app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def organizer_user():
    from models.user import User

    async with TestSessionLocal() as session:
        user = User(
            id=uuid.uuid4(),
            email="organizer@example.com",
            password_hash=hash_password("OrgPass123!"),
            full_name="Organizer User",
            role="organizer",
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return {"id": str(user.id), "role": user.role}


@pytest_asyncio.fixture
async def organizer_token(organizer_user):
    return create_access_token(data={"sub": organizer_user["id"], "role": "organizer"})


@pytest_asyncio.fixture
async def organizer_headers(organizer_token):
    return {"Authorization": f"Bearer {organizer_token}"}


@pytest_asyncio.fixture
async def customer_user():
    from models.user import User

    async with TestSessionLocal() as session:
        user = User(
            id=uuid.uuid4(),
            email="customer@example.com",
            password_hash=hash_password("CustPass123!"),
            full_name="Customer User",
            role="customer",
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return {"id": str(user.id), "role": user.role}


@pytest_asyncio.fixture
async def customer_token(customer_user):
    return create_access_token(data={"sub": customer_user["id"], "role": "customer"})


@pytest_asyncio.fixture
async def customer_headers(customer_token):
    return {"Authorization": f"Bearer {customer_token}"}


@pytest_asyncio.fixture
async def created_event(client: AsyncClient, organizer_headers):
    response = await client.post("/events/", json={
        "title": "Test Concert",
        "description": "A test event",
        "venue": "Test Venue",
        "date": "2026-06-15T20:00:00Z",
        "total_seats": 5,
    }, headers=organizer_headers)
    return response.json()
