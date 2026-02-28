from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.booking import Booking
from app.repositories.booking_repository import BookingRepository
from app.repositories.seat_repository import SeatRepository
from app.repositories.event_repository import EventRepository
from app.services.seat_service import SeatService
from app.schemas.booking_schema import BookingCreate, BookingResponse
from app.exceptions.custom_exceptions import (
    NotFoundException,
    BadRequestException,
    ConflictException,
)
from app.utils.constants import BookingStatus, SeatStatus


class BookingService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.booking_repo = BookingRepository(db)
        self.seat_repo = SeatRepository(db)
        self.event_repo = EventRepository(db)
        self.seat_service = SeatService(db)

    async def create_booking(
        self, data: BookingCreate, user_id: UUID
    ) -> BookingResponse:
        """
        Create a booking:
        1. Lock the requested seats
        2. Create a pending booking
        3. Link seats to the booking
        4. Update available_seats count
        """
        # Verify event exists
        event = await self.event_repo.get_by_id(data.event_id)
        if not event:
            raise NotFoundException(detail="Event not found")

        if len(data.seat_numbers) > event.available_seats:
            raise BadRequestException(
                detail=f"Only {event.available_seats} seats available"
            )

        # Lock seats (will raise if conflict)
        await self.seat_service.lock_seats(data.event_id, data.seat_numbers, user_id)

        # Get the seat objects to link them
        seats = await self.seat_repo.get_by_event_and_numbers(
            data.event_id, data.seat_numbers
        )

        # Create booking
        booking = Booking(
            user_id=user_id,
            event_id=data.event_id,
            status=BookingStatus.PENDING.value,
        )
        created_booking = await self.booking_repo.create(booking)

        # Link seats to booking
        seat_ids = [s.id for s in seats]
        await self.booking_repo.add_seats_to_booking(created_booking.id, seat_ids)

        return BookingResponse(
            id=created_booking.id,
            user_id=created_booking.user_id,
            event_id=created_booking.event_id,
            status=created_booking.status,
            seat_numbers=data.seat_numbers,
            created_at=created_booking.created_at,
        )

    async def confirm_booking(self, booking_id: UUID, user_id: UUID) -> BookingResponse:
        """
        Confirm a booking after payment:
        1. Change booking status to confirmed
        2. Change seat status to booked
        3. Decrease available_seats
        """
        booking = await self.booking_repo.get_by_id(booking_id)
        if not booking:
            raise NotFoundException(detail="Booking not found")

        if booking.user_id != user_id:
            raise BadRequestException(detail="You can only confirm your own bookings")

        if booking.status != BookingStatus.PENDING.value:
            raise ConflictException(
                detail=f"Booking is already {booking.status}"
            )

        # Get linked seat IDs
        seat_ids = await self.booking_repo.get_booking_seat_ids(booking_id)
        seats = await self.seat_repo.get_booked_by_booking(seat_ids)

        # Mark seats as booked
        seat_numbers = []
        for seat in seats:
            seat.status = SeatStatus.BOOKED.value
            seat.locked_until = None
            seat.locked_by = None
            seat_numbers.append(seat.seat_number)

        # Update available seats on event
        event = await self.event_repo.get_by_id(booking.event_id)
        if event:
            event.available_seats -= len(seats)

        # Update booking status
        booking.status = BookingStatus.CONFIRMED.value
        updated = await self.booking_repo.update(booking)

        return BookingResponse(
            id=updated.id,
            user_id=updated.user_id,
            event_id=updated.event_id,
            status=updated.status,
            seat_numbers=seat_numbers,
            created_at=updated.created_at,
        )

    async def cancel_booking(self, booking_id: UUID, user_id: UUID) -> BookingResponse:
        """
        Cancel a booking:
        1. Change booking status to cancelled
        2. Release seats back to available
        3. Increase available_seats
        """
        booking = await self.booking_repo.get_by_id(booking_id)
        if not booking:
            raise NotFoundException(detail="Booking not found")

        if booking.user_id != user_id:
            raise BadRequestException(detail="You can only cancel your own bookings")

        if booking.status == BookingStatus.CANCELLED.value:
            raise ConflictException(detail="Booking is already cancelled")

        # Get linked seat IDs
        seat_ids = await self.booking_repo.get_booking_seat_ids(booking_id)
        seats = await self.seat_repo.get_booked_by_booking(seat_ids)

        # Release seats
        seat_numbers = []
        for seat in seats:
            seat.status = SeatStatus.AVAILABLE.value
            seat.locked_until = None
            seat.locked_by = None
            seat_numbers.append(seat.seat_number)

        # Update available seats on event
        event = await self.event_repo.get_by_id(booking.event_id)
        if event:
            event.available_seats += len(seats)

        # Update booking status
        booking.status = BookingStatus.CANCELLED.value
        updated = await self.booking_repo.update(booking)

        return BookingResponse(
            id=updated.id,
            user_id=updated.user_id,
            event_id=updated.event_id,
            status=updated.status,
            seat_numbers=seat_numbers,
            created_at=updated.created_at,
        )

    async def get_booking(self, booking_id: UUID) -> BookingResponse:
        """Get a booking by ID."""
        booking = await self.booking_repo.get_by_id(booking_id)
        if not booking:
            raise NotFoundException(detail="Booking not found")

        seat_ids = await self.booking_repo.get_booking_seat_ids(booking_id)
        seats = await self.seat_repo.get_booked_by_booking(seat_ids)
        seat_numbers = [s.seat_number for s in seats]

        return BookingResponse(
            id=booking.id,
            user_id=booking.user_id,
            event_id=booking.event_id,
            status=booking.status,
            seat_numbers=seat_numbers,
            created_at=booking.created_at,
        )

    async def list_user_bookings(
        self, user_id: UUID, skip: int = 0, limit: int = 100
    ):
        """List bookings for a user."""
        bookings = await self.booking_repo.get_by_user(user_id, skip, limit)
        results = []
        for b in bookings:
            seat_ids = await self.booking_repo.get_booking_seat_ids(b.id)
            seats = await self.seat_repo.get_booked_by_booking(seat_ids)
            results.append(
                BookingResponse(
                    id=b.id,
                    user_id=b.user_id,
                    event_id=b.event_id,
                    status=b.status,
                    seat_numbers=[s.seat_number for s in seats],
                    created_at=b.created_at,
                )
            )
        return results
