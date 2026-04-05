from fastapi import APIRouter, Depends, status
from sqlmodel import Session
from typing import List
from app.database import get_session
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.services.user_service import UserService
from app.core.dependencies import get_current_user
from app.core.access_control import require_admin
from app.models.user import User

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/",
    response_model=List[UserResponse],
    summary="List all users [Admin]",
)
def list_users(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    require_admin(current_user)
    return UserService(session).get_all()


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user [Admin]",
)
def create_user(
    data: UserCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    require_admin(current_user)
    return UserService(session).create(data)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get a user by ID [Admin]",
)
def get_user(
    user_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    require_admin(current_user)
    return UserService(session).get_by_id(user_id)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update a user's role, email, or active status [Admin]",
)
def update_user(
    user_id: int,
    data: UserUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    require_admin(current_user)
    return UserService(session).update(user_id, data, requesting_user=current_user)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a user [Admin]",
)
def delete_user(
    user_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    require_admin(current_user)
    UserService(session).delete(user_id, requesting_user=current_user)
