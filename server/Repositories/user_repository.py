from server.Models.user import User, UserNotFound, UserAlreadyExists, UserInUse
from server.Repositories.interfaces.interface_user_repository import I_User_Repository
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from server.Repositories.orm import UserRow


class User_Repository(I_User_Repository):
    def __init__(self, session: Session):
        self.session = session

    # ---------- התחברות ----------
    def get_user_by_username(self, username: str) -> User | None:
        row = self.session.scalars(
            select(UserRow).where(UserRow.username == username)
        ).first()
        return self._to_entity(row) if row else None

    # ---------- הוספה ----------
    def add_user_(self, user: User) -> User:
        self.session.add(self._to_row(user))
        self._commit(user.username)
        return user


    # ---------- הצגה ----------
    def get_user_(self, user_id: UUID) -> User | None:
        row = self.session.get(UserRow, user_id)
        return self._to_entity(row) if row else None

    def get_all_user_(self) -> list[User]:
        rows = self.session.scalars(select(UserRow)).all()
        return [self._to_entity(r) for r in rows]

    # ---------- עריכה ----------
    def update_user_(self, user: User) -> User:
        row = self.session.get(UserRow, user.id)
        if row is None:
            raise UserNotFound(user.id)
        row.username=user.username
        row.password=user.password
        row.role=user.role
        row.name=user.name
        row.phone=user.phone
        self._commit(user.username)
        return self._to_entity(row)


    # ---------- מחיקה ----------
    def delete_user_(self, user_id: UUID) -> None:
        row = self.session.get(UserRow, user_id)
        if row is None:
            raise UserNotFound(user_id)
        self.session.delete(row)
        try:
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            raise UserInUse(user_id)

    # ---------- פנימי ----------
    def _commit(self, username: str) -> None:
        try:
            self.session.commit()
        except IntegrityError:                       # אימייל כפול (unique)
            self.session.rollback()
            raise UserAlreadyExists(username)

    @staticmethod
    def _to_entity(row: UserRow) -> User:
        return User(
            id=row.id,
            username=row.username,
            password=row.password,
            role=row.role,
            name=row.name,
            phone=row.phone,
        )


    @staticmethod
    def _to_row(user: User) -> UserRow:
        return UserRow(
            id=user.id,
            username=user.username,
            password=user.password,
            role=user.role,
            name=user.name,
            phone=user.phone,
        )
