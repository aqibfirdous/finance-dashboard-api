from typing import Optional
from sqlmodel import Session, select
from fastapi import HTTPException, status
from app.models.user import User
from app.core.security import verify_password, create_access_token


class AuthService:
    def __init__(self, session: Session):
        self.session = session

    def authenticate(self, username: str, password: str) -> str:
        """
        Validate credentials and return a JWT access token.
        Raises 401 on bad credentials, 403 if account is inactive.
        """
        user: Optional[User] = self.session.exec(
            select(User).where(User.username == username)
        ).first()

        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is inactive. Contact an administrator.",
            )

        return create_access_token(subject=user.username)
