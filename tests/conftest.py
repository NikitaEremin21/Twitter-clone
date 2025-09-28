from types import SimpleNamespace

import pytest_asyncio
from fastapi import Depends, Header, HTTPException, status
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.core.config import DATABASE_URL
from app.core.database import Base
from app.core.dependencies import get_current_user, get_db
from app.main import app
from app.models.user_model import User

test_engine = create_async_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    poolclass=StaticPool,
    echo=True,
)

TestingSessionLocal = async_sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


@pytest_asyncio.fixture(scope="function", autouse=True)
async def setup_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield


@pytest_asyncio.fixture
async def test_session():
    async with TestingSessionLocal() as session:
        yield session


async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session


async def override_get_current_user(api_key=Header(None), db=Depends(get_db)):
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="API key is missing",
        )

    result = await db.execute(select(User).where(User.api_key == api_key))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key"
        )
    return user


@pytest_asyncio.fixture
async def test_client():
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_get_current_user

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        yield client

    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def test_users(test_session):
    user_1 = User(name="test_user", api_key="test_api_key")
    user_2 = User(name="user_2", api_key="api_key_2")

    test_session.add_all([user_1, user_2])
    await test_session.commit()

    for u in (user_1, user_2):
        await test_session.refresh(u)

    return SimpleNamespace(current=user_1, user_2=user_2)
