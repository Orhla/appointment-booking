import uuid
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker

from app import database
from app.database import get_session
from app.main import app
from app.models.refresh_token import RefreshToken
from app.models.user import User


@pytest.mark.asyncio
async def test_get_session_commits_user_and_refresh_token(engine, monkeypatch):
    app.dependency_overrides.pop(get_session, None)

    test_session_factory = async_sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr(
        database, "get_session_factory", lambda: test_session_factory
    )

    email = f"commit-test-{uuid.uuid4().hex[:8]}@example.com"
    password = "correct-horse-battery"

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test.local/api"
    ) as client:
        response = await client.post(
            "auth/register",
            json={"email": email, "password": password},
        )

    assert response.status_code in (200, 201), response.text

    async with test_session_factory() as verify_session:
        user = await verify_session.scalar(
            select(User).where(User.email == email)
        )
        assert user is not None

        refresh_token = await verify_session.scalar(
            select(RefreshToken).where(
                RefreshToken.user_id == user.id,
                RefreshToken.revoked_at.is_(None),
            )
        )
        assert refresh_token is not None
        assert refresh_token.token_hash

        await verify_session.delete(user)
        await verify_session.commit()


@pytest.mark.asyncio
async def test_get_session_rolls_back_on_error(engine, monkeypatch):
    app.dependency_overrides.pop(get_session, None)

    test_session_factory = async_sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr(
        database, "get_session_factory", lambda: test_session_factory
    )

    email = f"rollback-test-{uuid.uuid4().hex[:8]}@example.com"

    with pytest.raises(RuntimeError, match="error"):
        async for session in get_session():
            session.add(
                User(
                    email=email,
                    password_hash="fake-hash",
                )
            )
            await session.flush()
            raise RuntimeError("error")

    async with test_session_factory() as verify_session:
        user = await verify_session.scalar(
            select(User).where(User.email == email)
        )
        assert user is None
