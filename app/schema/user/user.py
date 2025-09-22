# app/schema/user/user.py
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime

class UserListItem(BaseModel):
    id: int
    email: EmailStr
    full_name: str | None = None
    role: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class UserCreateRequest(BaseModel):
    email: EmailStr = Field(..., description="Email address for the new user")
    full_name: str = Field(..., description="Full name of the user")
    role: str = Field(..., description="Role (e.g. admin, user, viewer)")
    password: str = Field(..., min_length=6, description="Initial password for the user")
    is_active: bool = Field(default=True, description="Is the user active?")

class UserUpdateRequest(BaseModel):
    full_name: str | None = None
    role: str
    is_active: bool


class ResetPasswordRequest(BaseModel):
    password: str = Field(..., min_length=8, description="New password for the user")