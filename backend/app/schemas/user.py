from pydantic import BaseModel
from app.models.user import UserRole

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    full_name: str | None = None
    role: UserRole = UserRole.VIEWER

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: str | None
    role: UserRole
    is_active: bool
    model_config = {"from_attributes": True}

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class LoginRequest(BaseModel):
    username: str
    password: str
