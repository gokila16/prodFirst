import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class FeedbackCreate(BaseModel):
    recommendation_id: uuid.UUID
    user_id: uuid.UUID
    rating: Optional[int] = None           # 1=disliked, 2=neutral, 3=liked
    completed: bool = False
    difficulty_felt: Optional[str] = None  # too_easy | right | too_hard
    note: Optional[str] = None


class FeedbackUpdate(BaseModel):
    rating: Optional[int] = None
    completed: Optional[bool] = None
    difficulty_felt: Optional[str] = None
    note: Optional[str] = None


class FeedbackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    recommendation_id: uuid.UUID
    user_id: uuid.UUID
    rating: Optional[int]
    completed: bool
    difficulty_felt: Optional[str]
    note: Optional[str]
    created_at: datetime
