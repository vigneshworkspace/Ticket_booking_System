from uuid import UUID
from typing import Optional
from datetime import datetime, timezone
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.seat import Seat
from app.utils.constants import SeatStatus


class SeatRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_bulk(self, seats: list[Seat]) -> list[Seat]:
        self.db.add_all(seats)
        await self.db.flush()
        return seats

    async def get_by_event(self, event_id: UUID) -> list[Seat]:
        result = await self.db.execute(
            select(Seat)
            .where(Seat.event_id == event_id)
            .order_by(Seat.seat_number)
        )
        return list(result.scalars().all())

    async def get_available_by_event(self, event_id: UUID) -> list[Seat]:
        """Get available seats (including expired locked seats)."""
        now = datetime.now(timezone.utc)
        result = await self.db.execute(
            select(Seat).where(
                and_(
                    Seat.event_id == event_id,
                    Seat.status.in_([
                        SeatStatus.AVAILABLE.value,
                    ])
                )
            )
        )
        seats = list(result.scalars().all())

        # Also check for expired locks
        expired_result = await self.db.execute(
            select(Seat).where(
                and_(
                    Seat.event_id == event_id,
                    Seat.status == SeatStatus.LOCKED.value,
                    Seat.locked_until < now,
                )
            )
        )
        expired_seats = list(expired_result.scalars().all())

        # Release expired locks
        for seat in expired_seats:
            seat.status = SeatStatus.AVAILABLE.value
            seat.locked_until = None
            seat.locked_by = None

        if expired_seats:
            await self.db.flush()

        return seats + expired_seats

    async def get_by_event_and_numbers(
        self, event_id: UUID, seat_numbers: list[str]
    ) -> list[Seat]:
        result = await self.db.execute(
            select(Seat).where(
                and_(
                    Seat.event_id == event_id,
                    Seat.seat_number.in_(seat_numbers),
                )
            )
        )
        return list(result.scalars().all())

    async def get_by_event_and_numbers_for_update(
        self, event_id: UUID, seat_numbers: list[str]
    ) -> list[Seat]:
        """Get seats with row-level lock for update (SELECT ... FOR UPDATE)."""
        result = await self.db.execute(
            select(Seat)
            .where(
                and_(
                    Seat.event_id == event_id,
                    Seat.seat_number.in_(seat_numbers),
                )
            )
            .with_for_update()
        )
        return list(result.scalars().all())

    async def update(self, seat: Seat) -> Seat:
        await self.db.flush()
        await self.db.refresh(seat)
        return seat

    async def get_booked_by_booking(self, seat_ids: list[UUID]) -> list[Seat]:
        result = await self.db.execute(
            select(Seat).where(Seat.id.in_(seat_ids))
        )
        return list(result.scalars().all())
