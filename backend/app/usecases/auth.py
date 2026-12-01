from app.models.user import User
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.security import hash_password, verify_password, generate_refresh_token, hash_refresh_token, create_access_token
from app.lib.utils import normalise_email
from dataclasses import dataclass
from app.config import get_settings
from datetime import datetime, timedelta, timezone
from app.models.refresh_token import RefreshToken

class EmailTaken(Exception):
    pass

class InvalidCredentials(Exception):
    pass

class InvalidRefreshToken(Exception):
    pass

class UserBlocked(Exception):
    pass

@dataclass(frozen=True)
class TokenPair:
    access_token: str
    refresh_token: str


async def issue_tokens(session: AsyncSession, user: User) -> TokenPair:
    settings = get_settings()
    raw_refresh = generate_refresh_token()
    expires_at = datetime.now(timezone.utc) + timedelta(
        hours=settings.refresh_ttl_hours
    )

    session.add(
        RefreshToken(
            user_id=user.id,
            token_hash=hash_refresh_token(raw_refresh),
            expires_at=expires_at,
        )
    )
    await session.flush()
    access_token = create_access_token(user_id=user.id, role=user.role)
    return TokenPair(access_token=access_token, refresh_token=raw_refresh)


async def register(session: AsyncSession, email: str, password: str) -> tuple[User, TokenPair]:
    normalized_email = normalise_email(email)
    stmt = select(User).where(User.email == normalized_email)
    existing_user = await session.scalar(stmt)
    if existing_user:
        raise EmailTaken("Пользователь с таким email уже существует")
    user = User(email=normalized_email, password_hash=hash_password(password))
    session.add(user)
    await session.flush()

    tokens = await issue_tokens(session, user)
    await session.commit()
    await session.refresh(user)
    return user, tokens


async def login(session: AsyncSession, email: str, password: str) -> tuple[User, TokenPair]:
    normalized_email = normalise_email(email)
    stmt = select(User).where(User.email == normalized_email)
    user = await session.scalar(stmt)
    if (not user) or (not verify_password(password, user.password_hash)):
        raise InvalidCredentials("Неверный email или пароль")

    if user.is_blocked:
        raise UserBlocked("Учетная запись заблокирована")

    tokens = await issue_tokens(session, user)
    await session.commit()
    return user, tokens


async def refresh(session: AsyncSession, raw_refresh_token: str) -> TokenPair:
    token_hash = hash_refresh_token(raw_refresh_token)
    now = datetime.now(timezone.utc)

    stmt = (
        select(RefreshToken, User)
        .join(User, RefreshToken.user_id == User.id)
        .where(RefreshToken.token_hash == token_hash)
        .with_for_update(of=RefreshToken)
    )
    row = (await session.execute(stmt)).first()

    if not row:
        raise InvalidRefreshToken("Недействительный refresh token")

    stored_token, user = row
    if (
        stored_token.revoked_at is not None
        or stored_token.expires_at <= now
        or user.is_blocked
    ):
        raise InvalidRefreshToken("Недействительный refresh token")

    stored_token.revoked_at = now
    new_tokens = await issue_tokens(session, user)
    await session.commit()

    return new_tokens


async def logout(session: AsyncSession, raw_refresh_token: str | None) -> None:
    if not raw_refresh_token:
        return

    token_hash = hash_refresh_token(raw_refresh_token)
    stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    stored_token = await session.scalar(stmt)

    if not stored_token or stored_token.revoked_at is not None:
        return

    stored_token.revoked_at = datetime.now(timezone.utc)
    await session.commit()