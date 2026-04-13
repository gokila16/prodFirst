import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class UserCreate(BaseModel):
    timezone: str = "UTC"
    expertise_level: str = "beginner"
    daily_minutes: int = 30


class UserUpdate(BaseModel):
    timezone: Optional[str] = None
    expertise_level: Optional[str] = None
    daily_minutes: Optional[int] = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    timezone: str
    expertise_level: str
    daily_minutes: int
