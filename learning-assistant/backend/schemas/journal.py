import uuid
from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, ConfigDict


class JournalEntryCreate(BaseModel):
    user_id: uuid.UUID
    entry_date: date
    content: str
    tags: list[str] = []


class JournalEntryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    entry_date: date
    content: str
    tags: list[str]
    created_at: datetime


class WeeklyReviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    week_start: date
    summary: str
    feedback: Optional[str]
    generated_at: datetime
