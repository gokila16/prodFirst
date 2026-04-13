import uuid
from typing import Optional
from pydantic import BaseModel, ConfigDict


class TrackItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    track_id: uuid.UUID
    position: int
    concept: str
    title: str


class TrackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: Optional[str]
    tags: list[str]


class UserTrackCreate(BaseModel):
    track_id: uuid.UUID


class UserTrackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    track_id: uuid.UUID
    status: str
    track: Optional[TrackResponse] = None
