from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.event import Event
from app.models.seat import Seat
from app.repositories.event_repository import EventRepository
from app.repositories.seat_repository import SeatRepository
from app.schemas.event_schema import EventCreate, EventUpdate, EventResponse
from app.exceptions.custom_exceptions import NotFoundException, ForbiddenException


class EventService:
    def __init__(self, db: AsyncSession):
        self.event_repo = EventRepository(db)
        self.seat_repo = SeatRepository(db)

    async def create_event(self, data: EventCreate, organizer_id: UUID) -> EventResponse:
        """Create an event and auto-generate seats."""
        event = Event(
            title=data.title,
            description=data.description,
            venue=data.venue,
            date=data.date,
            total_seats=data.total_seats,
            available_seats=data.total_seats,
            organizer_id=organizer_id,
        )
        created_event = await self.event_repo.create(event)

        # Auto-generate seats (A1, A2, ..., A10, B1, B2, ...)
        seats = []
        seat_count = 0
        row_letter = ord("A")
        while seat_count < data.total_seats:
            for col in range(1, 11):  # 10 seats per row
                if seat_count >= data.total_seats:
                    break
                seat = Seat(
                    event_id=created_event.id,
                    seat_number=f"{chr(row_letter)}{col}",
                    status="available",
                )
                seats.append(seat)
                seat_count += 1
            row_letter += 1

        await self.seat_repo.create_bulk(seats)
        return EventResponse.model_validate(created_event)

    async def get_event(self, event_id: UUID) -> EventResponse:
        """Get an event by ID."""
        event = await self.event_repo.get_by_id(event_id)
        if not event:
            raise NotFoundException(detail="Event not found")
        return EventResponse.model_validate(event)

    async def list_events(self, skip: int = 0, limit: int = 100):
        """List all events."""
        events = await self.event_repo.get_all(skip=skip, limit=limit)
        total = await self.event_repo.count()
        return {
            "items": [EventResponse.model_validate(e) for e in events],
            "total": total,
        }

    async def update_event(
        self, event_id: UUID, data: EventUpdate, organizer_id: UUID
    ) -> EventResponse:
        """Update an event (only by its organizer)."""
        event = await self.event_repo.get_by_id(event_id)
        if not event:
            raise NotFoundException(detail="Event not found")
        if event.organizer_id != organizer_id:
            raise ForbiddenException(detail="You can only update your own events")

        if data.title is not None:
            event.title = data.title
        if data.description is not None:
            event.description = data.description
        if data.venue is not None:
            event.venue = data.venue
        if data.date is not None:
            event.date = data.date
        if data.total_seats is not None:
            event.total_seats = data.total_seats

        updated = await self.event_repo.update(event)
        return EventResponse.model_validate(updated)

    async def delete_event(self, event_id: UUID, organizer_id: UUID) -> None:
        """Delete an event (only by its organizer)."""
        event = await self.event_repo.get_by_id(event_id)
        if not event:
            raise NotFoundException(detail="Event not found")
        if event.organizer_id != organizer_id:
            raise ForbiddenException(detail="You can only delete your own events")
        await self.event_repo.delete(event)
