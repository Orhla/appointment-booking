from fastapi import Cookie, HTTPException, Depends
from app.models.user import User, Role
from app.security import decode_access_token
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.lib.types import Principal

def get_token_claims(
    access_token: str | None = Cookie(default=None),
) -> Principal:
    if not access_token:
        raise HTTPException(status_code=401, detail="Отсутствует access token")

    try:
        user_id, role = decode_access_token(access_token)
    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Неверный или недействительный токен",
        )

    return Principal(id=user_id, role=role)


async def get_user_by_id(session: AsyncSession, user_id: int) -> User | None:
    return await session.get(User, user_id)


async def get_current_user(
    principal: Principal = Depends(get_token_claims),
    session: AsyncSession = Depends(get_session),
) -> User:
    user = await get_user_by_id(session, principal.id)
    if not user:
        raise HTTPException(status_code=401, detail="Пользователь не найден")

    if user.is_blocked:
        raise HTTPException(status_code=403, detail="Учетная запись заблокирована")

    return user


def require_roles(*roles: Role):
    def role_checker(
        principal: Principal = Depends(get_token_claims),
    ) -> Principal:
        if principal.role not in roles:
            raise HTTPException(
                status_code=403,
                detail="Недостаточно прав",
            )
        return principal

    return role_checker