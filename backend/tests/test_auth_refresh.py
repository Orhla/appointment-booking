from datetime import datetime, timedelta, timezone
import jwt
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, select, update

from app.config import get_settings
from app.main import app
from app.models.refresh_token import RefreshToken
from app.models.user import Role, User


@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test.local",
    ) as c:
        yield c


async def test_protected_route_does_not_hit_db(make_auth_client, session):
    auth_client, user = await make_auth_client(role=Role.client)

    await session.execute(delete(User).where(User.id == user.id))
    await session.commit()

    response = await auth_client.get("/services/")
    assert response.status_code == 200


async def test_expired_access_401(client, make_user):
    user = await make_user()
    settings = get_settings()

    expired_payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": datetime.now(timezone.utc) - timedelta(minutes=5),
    }
    expired_token = jwt.encode(
        expired_payload,
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )

    client.cookies.set("access_token", expired_token, domain="test.local", path="/")
    response = await client.get("/services/")
    assert response.status_code == 401


async def test_refresh_issues_new_pair(client, make_user):
    user = await make_user(password="secret123")
    login_resp = await client.post(
        "/auth/login",
        json={"email": user.email, "password": "secret123"},
    )
    assert login_resp.status_code == 200

    old_refresh = client.cookies.get("refresh_token")
    assert old_refresh is not None

    refresh_resp = await client.post("/auth/refresh")
    assert refresh_resp.status_code == 204
    assert "access_token" in refresh_resp.cookies
    assert "refresh_token" in refresh_resp.cookies
    assert refresh_resp.cookies["refresh_token"] != old_refresh


async def test_refresh_rotates(client, make_user):
    user = await make_user(password="secret123")
    await client.post(
        "/auth/login",
        json={"email": user.email, "password": "secret123"},
    )
    old_refresh = client.cookies.get("refresh_token")

    first_refresh = await client.post("/auth/refresh")
    assert first_refresh.status_code == 204

    client.cookies.set("refresh_token", old_refresh, domain="test.local", path="/auth")
    second_refresh = await client.post("/auth/refresh")
    assert second_refresh.status_code == 401


async def test_refresh_without_cookie_401(client):
    response = await client.post("/auth/refresh")
    assert response.status_code == 401


async def test_refresh_expired_401(client, make_user, session):
    user = await make_user(password="secret123")
    await client.post(
        "/auth/login",
        json={"email": user.email, "password": "secret123"},
    )

    await session.execute(
        update(RefreshToken)
        .where(RefreshToken.user_id == user.id)
        .values(expires_at=datetime.now(timezone.utc) - timedelta(hours=1))
    )
    await session.commit()

    response = await client.post("/auth/refresh")
    assert response.status_code == 401


async def test_blocked_user_cannot_refresh(client, make_user, session):
    user = await make_user(password="secret123")
    await client.post(
        "/auth/login",
        json={"email": user.email, "password": "secret123"},
    )

    await session.execute(
        update(User).where(User.id == user.id).values(is_blocked=True)
    )
    await session.commit()

    response = await client.post("/auth/refresh")
    assert response.status_code == 401


async def test_blocked_user_cannot_login(client, make_user, session):
    user = await make_user(password="secret123")
    user.is_blocked = True
    await session.commit()

    response = await client.post(
        "/auth/login",
        json={"email": user.email, "password": "secret123"},
    )
    assert response.status_code == 403


async def test_logout_revokes_refresh(client, make_user, session):
    user = await make_user(password="secret123")
    await client.post(
        "/auth/login",
        json={"email": user.email, "password": "secret123"},
    )
    saved_refresh = client.cookies.get("refresh_token")

    logout_resp = await client.post("/auth/logout")
    assert logout_resp.status_code == 204

    stored = await session.scalar(
        select(RefreshToken).where(RefreshToken.user_id == user.id)
    )
    assert stored is not None
    assert stored.revoked_at is not None

    client.cookies.set("refresh_token", saved_refresh, domain="test.local", path="/auth")
    refresh_resp = await client.post("/auth/refresh")
    assert refresh_resp.status_code == 401
