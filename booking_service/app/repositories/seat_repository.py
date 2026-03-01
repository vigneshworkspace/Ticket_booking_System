from uuid import UUID
from typing import Optional
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from models.seat import Seat
from utils.constants import SeatStatus


class SeatRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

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

    async def get_booked_by_booking(self, seat_ids: list[UUID]) -> list[Seat]:
        result = await self.db.execute(
            select(Seat).where(Seat.id.in_(seat_ids))
        )
        return list(result.scalars().all())

    async def update(self, seat: Seat) -> Seat:
        await self.db.flush()
        await self.db.refresh(seat)
        return seat
