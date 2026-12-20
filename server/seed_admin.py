import bcrypt
import uuid

from server.DB.database import SessionLocal, engine
from server.Models.Enams import RoleEnum
from server.Models.user import User
from server.Repositories.orm import Base
from server.Repositories.user_repository import User_Repository
from server.config import (
    INITIAL_ADMIN_NAME,
    INITIAL_ADMIN_PASSWORD,
    INITIAL_ADMIN_PHONE,
    INITIAL_ADMIN_USERNAME,
)


def seed_admin() -> None:
    if not INITIAL_ADMIN_USERNAME:
        raise RuntimeError(
            "INITIAL_ADMIN_USERNAME is required. Set it in the root .env file "
            "before running the seed command."
        )
    if not INITIAL_ADMIN_PASSWORD:
        raise RuntimeError(
            "INITIAL_ADMIN_PASSWORD is required. Set it in the root .env file "
            "before running the seed command."
        )

    Base.metadata.create_all(engine)

    with SessionLocal() as session:
        repository = User_Repository(session)
        existing = repository.get_user_by_username(INITIAL_ADMIN_USERNAME)

        if existing is not None:
            if existing.role != RoleEnum.ADMIN:
                raise RuntimeError(
                    f"User '{INITIAL_ADMIN_USERNAME}' exists but is not an admin."
                )
            print(
                f"Initial admin '{INITIAL_ADMIN_USERNAME}' already exists; "
                "no changes were made."
            )
            return

        password_hash = bcrypt.hashpw(
            INITIAL_ADMIN_PASSWORD.encode("utf-8"),
            bcrypt.gensalt(),
        ).decode("utf-8")

        admin = User(
            id=uuid.uuid4(),
            username=INITIAL_ADMIN_USERNAME,
            password=password_hash,
            role=RoleEnum.ADMIN,
            name=INITIAL_ADMIN_NAME,
            phone=INITIAL_ADMIN_PHONE,
        )
        repository.add_user_(admin)
        print(f"Created initial admin '{INITIAL_ADMIN_USERNAME}'.")


if __name__ == "__main__":
    seed_admin()
