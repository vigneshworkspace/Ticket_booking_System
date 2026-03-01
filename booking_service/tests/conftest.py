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
async def organizer_headers(organizer_user):
    token = create_access_token(data={"sub": organizer_user["id"], "role": "organizer"})
    return {"Authorization": f"Bearer {token}"}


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
async def customer_headers(customer_user):
    token = create_access_token(data={"sub": customer_user["id"], "role": "customer"})
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def admin_user():
    from models.user import User

    async with TestSessionLocal() as session:
        user = User(
            id=uuid.uuid4(),
            email="admin@example.com",
            password_hash=hash_password("AdminPass123!"),
            full_name="Admin User",
            role="admin",
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return {"id": str(user.id), "role": user.role}


@pytest_asyncio.fixture
async def admin_headers(admin_user):
    token = create_access_token(data={"sub": admin_user["id"], "role": "admin"})
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def event_with_seats(organizer_user):
    from models.event import Event
    from models.seat import Seat
    from datetime import datetime, timezone

    event_id = uuid.uuid4()

    async with TestSessionLocal() as session:
        event = Event(
            id=event_id,
            title="Test Concert",
            description="A test event",
            venue="Test Venue",
            date=datetime(2026, 6, 15, 20, 0, 0, tzinfo=timezone.utc),
            total_seats=5,
            available_seats=5,
            organizer_id=uuid.UUID(organizer_user["id"]),
        )
        session.add(event)

        for i in range(1, 6):
            seat = Seat(
                id=uuid.uuid4(),
                event_id=event_id,
                seat_number=f"A{i}",
                status="available",
            )
            session.add(seat)

        await session.commit()
        await session.refresh(event)
        return {"id": str(event.id), "title": event.title}
