from fastapi import Cookie, HTTPException, Depends
from app.models.user import User, Role
from app.security import decode_access_token
from app.database import SessionDep
from dataclasses import dataclass

@dataclass(frozen=True)
class Principal:
    id: int
    role: Role

def get_token_claims(
    access_token: str | None = Cookie(default=None),
) -> Principal:
    if not access_token:
        raise HTTPException(status_code=401, detail="Отсутствует access token")

    user_id, role = decode_access_token(access_token)
    return Principal(id=user_id, role=role)


async def get_current_user(
    session: SessionDep,
    principal: Principal = Depends(get_token_claims),
) -> User:
    user = await session.get(User, principal.id)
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