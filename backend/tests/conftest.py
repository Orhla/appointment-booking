from datetime import UTC, datetime, timedelta
from decimal import Decimal
import uuid
import os
import subprocess


import jwt
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.config import get_settings
from app.database import Base, get_session
from app.main import app
from app.models.service import Service
from app.models.user import Role, User
from app.schemas.service import ServiceCreate
from app.security import create_access_token, hash_password
from app.usecases.services import create_service


@pytest.fixture(scope="session")
async def engine():
    server_url = make_url(get_settings().database_url)
    test_db = f"test_{uuid.uuid4().hex}"

    admin = create_async_engine(
        server_url.set(database="postgres"), isolation_level="AUTOCOMMIT"
    )
    async with admin.connect() as conn:
        await conn.execute(text(f'CREATE DATABASE "{test_db}"'))

    e = create_async_engine(server_url.set(database=test_db))
    try:
        env = {
            **os.environ,
            "DATABASE_URL": e.url.render_as_string(hide_password=False),
        }
        subprocess.run(
            ["alembic", "upgrade", "head"], env=env, check=True
        )
        yield e
    finally:
        await e.dispose()
        async with admin.connect() as conn:
            await conn.execute(text(f'DROP DATABASE "{test_db}" WITH (FORCE)'))
        await admin.dispose()


@pytest.fixture
async def session(engine):
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as s:
        yield s
        await s.rollback()


@pytest.fixture(autouse=True)
def override_db_session(session):
    async def _override_get_session():
        yield session

    app.dependency_overrides[get_session] = _override_get_session
    yield
    app.dependency_overrides.clear()


@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test.local/api"
    ) as c:
        yield c


@pytest.fixture
def make_user(session):
    async def _make_user(
        role: Role = Role.client,
        email: str | None = None,
        password: str = "correct-horse-battery",
    ) -> User:
        user = User(
            email=email or f"user-{uuid.uuid4().hex[:8]}@example.com",
            password_hash=hash_password(password),
            role=role,
        )
        session.add(user)
        await session.flush()
        await session.refresh(user)
        return user

    return _make_user


@pytest.fixture
async def make_auth_client(make_user):
    opened: list[AsyncClient] = []

    async def _make_auth_client(role: Role = Role.client) -> tuple[AsyncClient, User]:
        user = await make_user(role=role)
        token = create_access_token(user_id=user.id, role=user.role)
        c = AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test.local/api",
        )
        c.cookies.set("access_token", token, domain="test.local", path="/")
        opened.append(c)
        return c, user

    yield _make_auth_client

    for c in opened:
        await c.aclose()


@pytest.fixture
def make_service(session):
    async def _make_service(
        name: str | None = None,
        duration_min: int = 60,
        price: Decimal | int | str = Decimal("1500.00"),
    ) -> Service:
        data = ServiceCreate(
            name=name or f"Услуга-{uuid.uuid4().hex[:8]}",
            duration_min=duration_min,
            price=Decimal(str(price)),
        )
        return await create_service(session, data)

    return _make_service


@pytest.fixture
def make_token():
    def _make_token(
        user_id: int = 1,
        role: Role | str = Role.client,
        expires_delta: timedelta | None = None,
        secret: str | None = None,
    ) -> str:
        s = get_settings()
        now = datetime.now(UTC)
        delta = (
            expires_delta
            if expires_delta is not None
            else timedelta(minutes=s.access_ttl_minutes)
        )
        payload = {
            "sub": str(user_id),
            "role": role.value if isinstance(role, Role) else str(role),
            "iat": now,
            "exp": now + delta,
        }
        return jwt.encode(
            payload,
            secret or s.jwt_secret,
            algorithm=s.jwt_algorithm,
        )

    return _make_token
