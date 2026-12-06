from app.schemas.auth import RegisterRequest, LoginRequest, UserRead
from app.usecases.auth import register, login, EmailTaken, InvalidCredentials, UserBlocked, InvalidRefreshToken, refresh, logout
from fastapi import APIRouter, Depends, Response, HTTPException, Cookie
from app.dependencies import get_current_user
from app.models.user import User
from app.cookies import set_auth_cookies, clear_auth_cookies
from fastapi.responses import JSONResponse
from app.database import SessionDep

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserRead, status_code=201)
async def post_register(data: RegisterRequest, response: Response, session: SessionDep):
    user, tokens_pair = await register(session, data.email, data.password)
    set_auth_cookies(response, tokens_pair)
    return user


@router.post("/login", response_model=UserRead, status_code=200)
async def post_login(data: LoginRequest, response: Response, session: SessionDep):
    user, tokens_pair = await login(session, data.email, data.password)
    set_auth_cookies(response, tokens_pair)
    return user


@router.post("/logout", status_code=204)
async def post_logout(response: Response, session: SessionDep, refresh_token: str | None = Cookie(default=None)) -> None:
    await logout(session, refresh_token)
    clear_auth_cookies(response)


@router.get("/me", response_model=UserRead)
async def get_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.post("/refresh", status_code=204)
async def post_refresh(
    response: Response,
    session: SessionDep,
    refresh_token: str | None = Cookie(default=None),
) -> None:
    tokens_pair = await refresh(session, refresh_token)
    set_auth_cookies(response, tokens_pair)