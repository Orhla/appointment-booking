import argparse
import asyncio
import getpass
import sys

from sqlalchemy import select

from app.database import get_session_factory
from app.models.user import Role, User
from app.security import hash_password
from app.lib.utils import normalise_email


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


def get_password() -> str:
    password = getpass.getpass("Введите пароль администратора: ")
    if not password.strip():
        print("Ошибка: пароль не может быть пустым.", file=sys.stderr)
        sys.exit(1)

    confirm = getpass.getpass("Повторите пароль: ")
    if password != confirm:
        print("Ошибка: пароли не совпадают.", file=sys.stderr)
        sys.exit(1)

    return password


async def seed_admin(raw_email: str, password: str) -> None:
    email = normalise_email(raw_email)
    session_factory = get_session_factory()

    async with session_factory() as session:
        stmt = select(User).where(User.email == email)
        existing_user = await session.scalar(stmt)

        if existing_user:
            print(f"Пользователь с email {email} уже существует.")
            return

        admin_user = User(
            email=email,
            password_hash=hash_password(password),
            role=Role.admin,
        )
        session.add(admin_user)
        await session.commit()
        print(f"Администратор {email} успешно создан.")


def main() -> None:
    args = parse_args()
    password = get_password()
    asyncio.run(seed_admin(raw_email=args.email, password=password))


if __name__ == "__main__":
    main()