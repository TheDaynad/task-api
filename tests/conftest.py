from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from httpx import AsyncClient, ASGITransport
import pytest_asyncio

from app.db.base import Base
from app.models.user import User
from app.models.task import Task
from app.main import app
from app.db.database import get_db
import os


TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL","postgresql+asyncpg://task_api_test:000@localhost:5433/test_db")


@pytest_asyncio.fixture
async def test_engine():
    engine = create_async_engine(TEST_DATABASE_URL)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def setup_database(test_engine):
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session(setup_database, test_engine):
    TestSessionLocal = async_sessionmaker(bind=test_engine)

    async with TestSessionLocal() as db_session:
        yield db_session


@pytest_asyncio.fixture
async def override_get_db(db_session):
    async def _override_get_db():
        yield db_session

    return _override_get_db


@pytest_asyncio.fixture
async def override_dependency(override_get_db):
    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def client(override_dependency):
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app),base_url="http://test") as client:
            yield client

@pytest_asyncio.fixture
async def create_user(client):
    response_user = await client.post("/users",json={"username":"nikita","email":"test@gmail.com"})
    user = response_user.json()
    return user

@pytest_asyncio.fixture
async def create_task(client,create_user):
    response_task = await client.post("/tasks",json={"title":"test","description":"test","user_id":create_user["id"]})
    task = response_task.json()
    return task
