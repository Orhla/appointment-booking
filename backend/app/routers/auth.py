from app.schemas.auth import RegisterRequest, LoginRequest, UserRead
from app.usecases.auth import register, login, EmailTaken, InvalidCredentials, UserBlocked, InvalidRefreshToken, refresh, logout
from fastapi import APIRouter, Depends, Response, HTTPException, Cookie
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.config import get_settings
from app.dependencies import get_current_user
from app.models.user import User
from app.lib.types import TokenPair
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/auth", tags=["auth"])

def set_auth_cookies(response: Response, pair: TokenPair) -> None:
    settings = get_settings()
    response.set_cookie(
        key="access_token",
        value=pair.access_token,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        max_age=settings.access_ttl_minutes * 60,
        path="/",
    )
    response.set_cookie(
        key="refresh_token",
        value=pair.refresh_token,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        max_age=settings.refresh_ttl_hours * 3600,
        path="/auth",
    )


def clear_auth_cookies(response: Response) -> None:
    settings = get_settings()
    response.delete_cookie(
        key="access_token",
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        path="/",
    )
    response.delete_cookie(
        key="refresh_token",
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        path="/auth",
    )


@router.post("/register", response_model=UserRead, status_code=201)
async def post_register(data: RegisterRequest, response: Response, session: AsyncSession = Depends(get_session)):
    try:
        user, tokens_pair = await register(session, data.email, data.password)
    except EmailTaken as e:
        raise HTTPException(status_code=409, detail=str(e))
    set_auth_cookies(response, tokens_pair)
    return user


@router.post("/login", response_model=UserRead, status_code=200)
async def post_login(data: LoginRequest, response: Response, session: AsyncSession = Depends(get_session)):
    try:
        user, tokens_pair = await login(session, data.email, data.password)
    except InvalidCredentials as e:
        raise HTTPException(status_code=401, detail=str(e))
    except UserBlocked as e:
        raise HTTPException(status_code=403, detail=str(e))
    set_auth_cookies(response, tokens_pair)
    return user


@router.post("/logout", status_code=204)
async def post_logout(response: Response, refresh_token: str | None = Cookie(default=None), session: AsyncSession = Depends(get_session)) -> None:
    await logout(session, refresh_token)
    clear_auth_cookies(response)


@router.get("/me", response_model=UserRead)
async def get_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.post("/refresh", status_code=204)
async def post_refresh(
    response: Response,
    refresh_token: str | None = Cookie(default=None),
    session: AsyncSession = Depends(get_session),
) -> Response:
    if not refresh_token:
        err_response = JSONResponse(
            status_code=401,
            content={"detail": "Отсутствует refresh token"},
        )
        clear_auth_cookies(err_response)
        return err_response

    try:
        tokens_pair = await refresh(session, refresh_token)
    except InvalidRefreshToken as e:
        err_response = JSONResponse(
            status_code=401,
            content={"detail": str(e)},
        )
        clear_auth_cookies(err_response)
        return err_response

    set_auth_cookies(response, tokens_pair)
    response.status_code = 204
    return response