from sqlalchemy import Column, ForeignKey, Table
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base

booking_seats = Table(
    "booking_seats",
    Base.metadata,
    Column("booking_id", UUID(as_uuid=True), ForeignKey("bookings.id", ondelete="CASCADE"), primary_key=True),
    Column("seat_id", UUID(as_uuid=True), ForeignKey("seats.id", ondelete="CASCADE"), primary_key=True),
)
