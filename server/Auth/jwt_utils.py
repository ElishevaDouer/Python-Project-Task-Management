from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID

import jwt

from server.config import JWT_SECRET_KEY


JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_MINUTES = 60


def create_token(
    data: dict[str, Any],
    expires_delta: timedelta | None = None,
) -> str:
    payload = data.copy()
    if expires_delta is None:
        expires_delta = timedelta(minutes=JWT_EXPIRATION_MINUTES)
    expiration = datetime.now(timezone.utc) + expires_delta
    payload["exp"] = expiration
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def create_access_token(user_id: UUID, role: str) -> str:
    now = datetime.now(timezone.utc)
    return create_token(
        {
            "sub": str(user_id),
            "role": role,
            "iat": now,
        },
        expires_delta=timedelta(minutes=JWT_EXPIRATION_MINUTES),
    )


def decode_access_token(token: str) -> dict[str, Any]:
    try:
        return jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
            options={"require": ["exp"]},
        )
    except jwt.InvalidTokenError:
        raise ValueError("Invalid JWT") from None
