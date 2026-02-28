from uuid import UUID
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.services.event_service import EventService
from app.schemas.event_schema import EventCreate, EventUpdate, EventResponse
from app.utils.constants import UserRole

router = APIRouter(prefix="/events", tags=["Events"])


@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(
    data: EventCreate,
    current_user=Depends(require_role(UserRole.ORGANIZER, UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    """Create a new event (Organizer/Admin only)."""
    service = EventService(db)
    return await service.create_event(data, current_user.id)


@router.get("/", response_model=list[EventResponse])
async def list_events(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List all events (public)."""
    service = EventService(db)
    result = await service.list_events(skip=skip, limit=limit)
    return result["items"]


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get event details (public)."""
    service = EventService(db)
    return await service.get_event(event_id)


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: UUID,
    data: EventUpdate,
    current_user=Depends(require_role(UserRole.ORGANIZER, UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    """Update an event (Organizer who created it / Admin)."""
    service = EventService(db)
    return await service.update_event(event_id, data, current_user.id)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(
    event_id: UUID,
    current_user=Depends(require_role(UserRole.ORGANIZER, UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    """Delete an event (Organizer who created it / Admin)."""
    service = EventService(db)
    await service.delete_event(event_id, current_user.id)
