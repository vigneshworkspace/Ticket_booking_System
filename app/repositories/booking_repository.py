from uuid import UUID
from typing import Optional
from sqlalchemy import select, func, insert
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.booking import Booking
from app.models.booking_seat import booking_seats


class BookingRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, booking: Booking) -> Booking:
        self.db.add(booking)
        await self.db.flush()
        await self.db.refresh(booking)
        return booking

    async def get_by_id(self, booking_id: UUID) -> Optional[Booking]:
        result = await self.db.execute(
            select(Booking).where(Booking.id == booking_id)
        )
        return result.scalar_one_or_none()

    async def get_by_user(self, user_id: UUID, skip: int = 0, limit: int = 100) -> list[Booking]:
        result = await self.db.execute(
            select(Booking)
            .where(Booking.user_id == user_id)
            .order_by(Booking.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Booking]:
        result = await self.db.execute(
            select(Booking).order_by(Booking.created_at.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def count(self) -> int:
        result = await self.db.execute(select(func.count(Booking.id)))
        return result.scalar()

    async def update(self, booking: Booking) -> Booking:
        await self.db.flush()
        await self.db.refresh(booking)
        return booking

    async def add_seats_to_booking(self, booking_id: UUID, seat_ids: list[UUID]) -> None:
        """Add seat associations to a booking."""
        for seat_id in seat_ids:
            await self.db.execute(
                insert(booking_seats).values(
                    booking_id=booking_id, seat_id=seat_id
                )
            )
        await self.db.flush()

    async def get_booking_seat_ids(self, booking_id: UUID) -> list[UUID]:
        """Get seat IDs associated with a booking."""
        result = await self.db.execute(
            select(booking_seats.c.seat_id).where(
                booking_seats.c.booking_id == booking_id
            )
        )
        return [row[0] for row in result.fetchall()]
