from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from datetime import datetime


class BookingCreate(BaseModel):
    event_id: UUID
    seat_numbers: list[str]


class BookingResponse(BaseModel):
    id: UUID
    user_id: UUID
    event_id: UUID
    status: str
    seat_numbers: list[str] = []
    created_at: datetime

    class Config:
        from_attributes = True
