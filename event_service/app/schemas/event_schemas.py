from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional


class EventCreate(BaseModel):
    title: str
    description: Optional[str] = None
    venue: str
    date: datetime
    total_seats: int


class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    venue: Optional[str] = None
    date: Optional[datetime] = None
    total_seats: Optional[int] = None


class EventResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str]
    venue: str
    date: datetime
    total_seats: int
    available_seats: int
    organizer_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
