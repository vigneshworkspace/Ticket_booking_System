from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from datetime import datetime


class SeatResponse(BaseModel):
    id: UUID
    event_id: UUID
    seat_number: str
    status: str
    locked_until: Optional[datetime] = None

    class Config:
        from_attributes = True


class SeatLockRequest(BaseModel):
    seat_numbers: list[str]


class SeatStatusUpdate(BaseModel):
    status: str
