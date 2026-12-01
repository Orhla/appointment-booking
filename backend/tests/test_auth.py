import uuid
from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.config import get_settings
from app.models.user import Role


def new_email() -> str:
    return f"user-{uuid.uuid4().hex[:8]}@example.com"


async def test_register_returns_user_and_sets_httponly_cookie(client):
    email = new_email()

    response = await client.post(
        "/auth/register", json={"email": email, "password": "correct-horse-battery"}
    )

    assert response.status_code == 201
    body = response.json()
    assert set(body) == {"id", "email", "role"}
    assert body["email"] == email
    assert body["role"] == "client"

    cookie = response.headers["set-cookie"].lower()
    assert "access_token=" in cookie
    assert "httponly" in cookie
    assert "samesite=lax" in cookie


@pytest.mark.parametrize("case", ["wrong_password", "unknown_email"])
async def test_login_failure_looks_the_same(case, client, make_user):
    user = await make_user(password="correct-horse-battery")
    email = user.email if case == "wrong_password" else new_email()

    response = await client.post(
        "/auth/login", json={"email": email, "password": "wrong-password-123"}
    )

    assert response.status_code == 401
    assert "set-cookie" not in response.headers
    assert response.json() == {"detail": "Неверный email или пароль"}


async def test_me_returns_current_user(make_auth_client):
    http, user = await make_auth_client(Role.master)

    response = await http.get("/auth/me")

    assert response.status_code == 200
    assert response.json() == {"id": user.id, "email": user.email, "role": "master"}


async def test_me_with_forged_token_returns_401(client, make_user):
    user = await make_user()
    settings = get_settings()
    forged = jwt.encode(
        {
            "sub": str(user.id),
            "role": "admin",
            "exp": datetime.now(UTC) + timedelta(minutes=5),
        },
        "not-the-real-secret",
        algorithm=settings.jwt_algorithm,
    )
    client.cookies.set("access_token", forged)

    response = await client.get("/auth/me")

    assert response.status_code == 401


async def test_register_duplicate_email_returns_409(client, make_user):
    existing = await make_user(email=new_email().lower())

    response = await client.post(
        "/auth/register",
        json={
            "email": existing.email.upper(),
            "password": "correct-horse-battery",
        },
    )

    assert response.status_code == 409
    assert "set-cookie" not in response.headers


async def test_login_cookie_gives_access_to_me(client, make_user):
    password = "correct-horse-battery"
    user = await make_user(password=password)

    login_response = await client.post(
        "/auth/login", json={"email": user.email, "password": password}
    )
    assert login_response.status_code == 200

    me_response = await client.get("/auth/me")
    assert me_response.status_code == 200
    assert me_response.json() == {
        "id": user.id,
        "email": user.email,
        "role": str(user.role),
    }


async def test_logout_clears_cookie(make_auth_client):
    http, _ = await make_auth_client()

    logout_response = await http.post("/auth/logout")
    assert logout_response.status_code == 204

    me_response = await http.get("/auth/me")
    assert me_response.status_code == 401


async def test_me_with_expired_token_returns_401(client, make_user, make_token):
    user = await make_user()
    expired_token = make_token(
        user_id=user.id,
        role=user.role,
        expires_delta=timedelta(minutes=-5),
    )
    client.cookies.set("access_token", expired_token)

    response = await client.get("/auth/me")

    assert response.status_code == 401


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "not-an-email", "password": "correct-horse-battery"},
        {"email": "user@example.com", "password": "short"},
        {"email": "", "password": "correct-horse-battery"},
    ],
)
async def test_register_validation(client, payload):
    response = await client.post("/auth/register", json=payload)
    assert response.status_code == 422
