from fastapi import APIRouter, Depends
from sqlmodel import Session
from app.database import get_session
from app.schemas.auth import LoginRequest, Token
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/login",
    response_model=Token,
    summary="Log in with username + password, receive a JWT",
)
def login(payload: LoginRequest, session: Session = Depends(get_session)):
    token = AuthService(session).authenticate(payload.username, payload.password)
    return Token(access_token=token)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Return the currently authenticated user's profile",
)
def me(current_user: User = Depends(get_current_user)):
    return current_user
