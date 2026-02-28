from uuid import UUID
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.seat_repository import SeatRepository
from app.schemas.seat_schema import SeatResponse
from app.exceptions.custom_exceptions import (
    NotFoundException,
    ConflictException,
    BadRequestException,
)
from app.utils.constants import SeatStatus
from app.core.config import get_settings

settings = get_settings()


class SeatService:
    def __init__(self, db: AsyncSession):
        self.seat_repo = SeatRepository(db)

    async def list_seats(self, event_id: UUID) -> list[SeatResponse]:
        """List all seats for an event."""
        seats = await self.seat_repo.get_by_event(event_id)
        return [SeatResponse.model_validate(s) for s in seats]

    async def lock_seats(
        self, event_id: UUID, seat_numbers: list[str], user_id: UUID
    ) -> list[SeatResponse]:
        """
        Lock seats for a user using DB row-level locking.
        Seats are locked for SEAT_LOCK_TIMEOUT_SECONDS seconds.
        """
        if not seat_numbers:
            raise BadRequestException(detail="No seat numbers provided")

        # Get seats with row-level lock (SELECT ... FOR UPDATE)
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
        locked_seats = []

        for seat in seats:
            # Check if seat is already booked
            if seat.status == SeatStatus.BOOKED.value:
                raise ConflictException(
                    detail=f"Seat {seat.seat_number} is already booked"
                )

            # Check if seat is locked by another user (and lock hasn't expired)
            if (
                seat.status == SeatStatus.LOCKED.value
                and seat.locked_by != user_id
                and seat.locked_until
                and seat.locked_until > now
            ):
                raise ConflictException(
                    detail=f"Seat {seat.seat_number} is temporarily locked by another user"
                )

            # Lock the seat
            seat.status = SeatStatus.LOCKED.value
            seat.locked_by = user_id
            seat.locked_until = now + timedelta(
                seconds=settings.SEAT_LOCK_TIMEOUT_SECONDS
            )
            locked_seats.append(SeatResponse.model_validate(seat))

        return locked_seats

    async def release_seats(self, event_id: UUID, seat_numbers: list[str]) -> None:
        """Release locked seats back to available."""
        seats = await self.seat_repo.get_by_event_and_numbers(event_id, seat_numbers)
        for seat in seats:
            if seat.status == SeatStatus.LOCKED.value:
                seat.status = SeatStatus.AVAILABLE.value
                seat.locked_until = None
                seat.locked_by = None
