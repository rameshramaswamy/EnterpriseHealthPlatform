from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    health_goal: Optional[str] = "tracking"

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, description="Must be at least 8 chars")
    average_cycle_length: Optional[int] = 28

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(UserBase):
    id: str
    average_cycle_length: int
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str