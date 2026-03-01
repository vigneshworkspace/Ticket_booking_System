from pydantic import BaseModel
from uuid import UUID
from datetime import datetime


class PaymentCreate(BaseModel):
    booking_id: UUID
    amount: float


class PaymentResponse(BaseModel):
    id: UUID
    booking_id: UUID
    amount: float
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
