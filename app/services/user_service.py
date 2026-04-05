from typing import List
from sqlmodel import Session, select
from fastapi import HTTPException, status
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import hash_password


class UserService:
    def __init__(self, session: Session):
        self.session = session

    # ── Queries ───────────────────────────────────────────────────────────────

    def get_all(self) -> List[User]:
        return self.session.exec(select(User).order_by(User.id)).all()

    def get_by_id(self, user_id: int) -> User:
        user = self.session.get(User, user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return user

    # ── Mutations ─────────────────────────────────────────────────────────────

    def create(self, data: UserCreate) -> User:
        self._assert_username_free(data.username)
        self._assert_email_free(data.email)

        user = User(
            username=data.username,
            email=data.email,
            hashed_password=hash_password(data.password),
            role=data.role,
        )
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    def update(self, user_id: int, data: UserUpdate, requesting_user: User) -> User:
        user = self.get_by_id(user_id)
        self._assert_not_self_lockout(user, data, requesting_user)

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(user, field, value)

        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    def delete(self, user_id: int, requesting_user: User) -> None:
        if user_id == requesting_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot delete your own account",
            )
        user = self.get_by_id(user_id)
        self.session.delete(user)
        self.session.commit()

    # ── Guards ────────────────────────────────────────────────────────────────

    def _assert_username_free(self, username: str) -> None:
        if self.session.exec(select(User).where(User.username == username)).first():
            raise HTTPException(status_code=400, detail="Username already taken")

    def _assert_email_free(self, email: str) -> None:
        if self.session.exec(select(User).where(User.email == email)).first():
            raise HTTPException(status_code=400, detail="Email already registered")

    def _assert_not_self_lockout(
        self, target: User, data: UserUpdate, requester: User
    ) -> None:
        if target.id != requester.id:
            return
        if data.is_active is False:
            raise HTTPException(400, "You cannot deactivate your own account")
        if data.role is not None and data.role != requester.role:
            raise HTTPException(400, "You cannot change your own role")
