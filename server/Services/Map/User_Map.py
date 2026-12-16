from uuid import UUID

from server.Models.user import User

from server.Schemas.user_schemas import UserOut, UserIn


def User_in_to_User(user_in: UserIn, user_id: UUID) -> User:
    return User(
        id=user_id,
        username=user_in.username,
        password=user_in.password,
        role=user_in.role,
        name=user_in.name,
        phone=user_in.phone,
    )


def User_to_User_out(user: User) -> UserOut:
    return UserOut(
        id=user.id,
        username=user.username,
        role=user.role,
        name=user.name,
        phone=user.phone,
    )

