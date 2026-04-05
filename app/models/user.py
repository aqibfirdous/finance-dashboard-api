from enum import Enum
from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field


class UserRole(str, Enum):
    viewer  = "viewer"
    analyst = "analyst"
    admin   = "admin"


class User(SQLModel, table=True):
    __tablename__ = "users"

    id:              Optional[int]      = Field(default=None, primary_key=True)
    username:        str                = Field(max_length=50, unique=True, index=True)
    email:           str                = Field(max_length=120, unique=True, index=True)
    hashed_password: str
    role:            UserRole           = Field(default=UserRole.viewer)
    is_active:       bool               = Field(default=True)
    created_at:      Optional[datetime] = Field(default=None)
    updated_at:      Optional[datetime] = Field(default=None)
