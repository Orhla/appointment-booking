from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.usecases.auth import EmailTaken, InvalidCredentials, UserBlocked, InvalidRefreshToken
from app.cookies import clear_auth_cookies
from app.security import InvalidAccessToken

async def email_taken_handler(request: Request, exc: EmailTaken) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": "Email is already taken"})


async def invalid_credentials_handler(request: Request, exc: InvalidCredentials) -> JSONResponse:
    return JSONResponse(status_code=401, content={"detail": "Неверный email или пароль"})


async def user_blocked_handler(request: Request, exc: UserBlocked) -> JSONResponse:
    return JSONResponse(status_code=403, content={"detail": "Учетная запись заблокирована"})


async def invalid_refresh_token_handler(request: Request, exc: InvalidRefreshToken) -> JSONResponse:
    response = JSONResponse(
        status_code=401,
        content={"detail": "Недействительный refresh token"},
    )
    clear_auth_cookies(response)
    return response


async def invalid_access_token_handler(request: Request, exc: InvalidAccessToken) -> JSONResponse:
    response = JSONResponse(
        status_code=401,
        content={"detail": "Недействительный access token"},
    )
    return response


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(EmailTaken, email_taken_handler)
    app.add_exception_handler(InvalidCredentials, invalid_credentials_handler)
    app.add_exception_handler(UserBlocked, user_blocked_handler)
    app.add_exception_handler(InvalidRefreshToken, invalid_refresh_token_handler)
    app.add_exception_handler(InvalidAccessToken, invalid_access_token_handler)