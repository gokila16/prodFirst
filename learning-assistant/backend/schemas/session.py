import uuid
from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, ConfigDict


class SessionCreate(BaseModel):
    user_id: uuid.UUID
    available_mins: int


class SessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    session_date: date
    available_mins: int
    agent_reasoning: dict
    created_at: datetime
