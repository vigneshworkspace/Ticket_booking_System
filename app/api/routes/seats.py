from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.services.seat_service import SeatService
from app.schemas.seat_schema import SeatResponse, SeatLockRequest

router = APIRouter(prefix="/events", tags=["Seats"])


@router.get("/{event_id}/seats", response_model=list[SeatResponse])
async def list_seats(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """List all seats for an event (public)."""
    service = SeatService(db)
    return await service.list_seats(event_id)


@router.post("/{event_id}/seats/lock", response_model=list[SeatResponse])
async def lock_seats(
    event_id: UUID,
    data: SeatLockRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Lock seats for booking (authenticated users)."""
    service = SeatService(db)
    return await service.lock_seats(event_id, data.seat_numbers, current_user.id)
