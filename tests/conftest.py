import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.core.database import Base, get_db
from app.main import app

# Use SQLite for testing (in-memory)
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = async_sessionmaker(
    bind=test_engine, class_=AsyncSession, expire_on_commit=False
)


async def override_get_db():
    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    """Create tables before each test and drop after."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client():
    """Async test client."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def auth_token_customer(client: AsyncClient):
    """Register and login a customer, return the token."""
    await client.post(
        "/auth/register",
        json={
            "email": "customer@test.com",
            "password": "password123",
            "full_name": "Test Customer",
            "role": "customer",
        },
    )
    response = await client.post(
        "/auth/login",
        json={"email": "customer@test.com", "password": "password123"},
    )
    return response.json()["access_token"]


@pytest_asyncio.fixture
async def auth_token_organizer(client: AsyncClient):
    """Register and login an organizer, return the token."""
    await client.post(
        "/auth/register",
        json={
            "email": "organizer@test.com",
            "password": "password123",
            "full_name": "Test Organizer",
            "role": "organizer",
        },
    )
    response = await client.post(
        "/auth/login",
        json={"email": "organizer@test.com", "password": "password123"},
    )
    return response.json()["access_token"]


@pytest_asyncio.fixture
async def auth_token_admin(client: AsyncClient):
    """Register and login an admin, return the token."""
    await client.post(
        "/auth/register",
        json={
            "email": "admin@test.com",
            "password": "password123",
            "full_name": "Test Admin",
            "role": "admin",
        },
    )
    response = await client.post(
        "/auth/login",
        json={"email": "admin@test.com", "password": "password123"},
    )
    return response.json()["access_token"]


def auth_header(token: str):
    return {"Authorization": f"Bearer {token}"}
