from uuid import UUID
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from repositories.seat_repository import SeatRepository
from exceptions.custom_exceptions import (
    NotFoundException,
    ConflictException,
    BadRequestException,
)
from utils.constants import SeatStatus
from core.config import settings


class SeatService:
    def __init__(self, db: AsyncSession):
        self.seat_repo = SeatRepository(db)

    async def lock_seats(
        self, event_id: UUID, seat_numbers: list[str], user_id: UUID
    ) -> list:
        if not seat_numbers:
            raise BadRequestException(detail="No seat numbers provided")

        seats = await self.seat_repo.get_by_event_and_numbers_for_update(
            event_id, seat_numbers
        )

        if len(seats) != len(seat_numbers):
            found = {s.seat_number for s in seats}
            missing = set(seat_numbers) - found
            raise NotFoundException(
                detail=f"Seats not found: {', '.join(missing)}"
            )

        now = datetime.now(timezone.utc)

        for seat in seats:
            if seat.status == SeatStatus.BOOKED.value:
                raise ConflictException(
                    detail=f"Seat {seat.seat_number} is already booked"
                )

            if (
                seat.status == SeatStatus.LOCKED.value
                and seat.locked_by != user_id
                and seat.locked_until
                and seat.locked_until > now
            ):
                raise ConflictException(
                    detail=f"Seat {seat.seat_number} is temporarily locked by another user"
                )

            seat.status = SeatStatus.LOCKED.value
            seat.locked_by = user_id
            seat.locked_until = now + timedelta(
                seconds=settings.SEAT_LOCK_TIMEOUT_SECONDS
            )

        return seats
