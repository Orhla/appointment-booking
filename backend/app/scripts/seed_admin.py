import argparse
import asyncio
import getpass
import sys

from sqlalchemy import select
from pydantic import ValidationError

from app.database import get_session_factory
from app.models.user import Role, User
from app.security import hash_password
from app.lib.utils import normalise_email
from app.schemas.auth import RegisterRequest


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Разовое создание учетной записи администратора."
    )
    parser.add_argument(
        "--email",
        required=True,
        help="Email администратора (например, admin@example.com)",
    )
    return parser.parse_args()

def get_validated_credentials(raw_email: str) -> RegisterRequest:
    password = getpass.getpass("Введите пароль администратора: ")
    confirm = getpass.getpass("Повторите пароль: ")

    if password != confirm:
        print("Ошибка: пароли не совпадают.", file=sys.stderr)
        sys.exit(1)

    try:
        return RegisterRequest(email=raw_email, password=password)
    except ValidationError as exc:
        print("Ошибка валидации данных:", file=sys.stderr)
        for err in exc.errors():
            field = err["loc"]
            print(f" - {field}: {err['msg']}", file=sys.stderr)
        sys.exit(1)

async def seed_admin(creds: RegisterRequest) -> None:
    email = normalise_email(creds.email)
    session_factory = get_session_factory()

    async with session_factory() as session:
        stmt = select(User).where(User.email == email)
        existing_user = await session.scalar(stmt)

        if existing_user:
            print(f"Пользователь с email {email} уже существует.")
            return

        admin_user = User(
            email=email,
            password_hash=hash_password(creds.password),
            role=Role.admin,
        )
        session.add(admin_user)
        await session.commit()
        print(f"Администратор {email} успешно создан.")


def main() -> None:
    args = parse_args()
    creds = get_validated_credentials(args.email)
    asyncio.run(seed_admin(creds))


if __name__ == "__main__":
    main()