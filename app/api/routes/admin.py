from uuid import UUID
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import require_role
from app.services.user_service import UserService
from app.repositories.event_repository import EventRepository
from app.repositories.booking_repository import BookingRepository
from app.repositories.payment_repository import PaymentRepository
from app.schemas.user_schema import UserResponse
from app.utils.constants import UserRole

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/reports")
async def get_reports(
    current_user=Depends(require_role(UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    """Get admin dashboard reports (Admin only)."""
    event_repo = EventRepository(db)
    booking_repo = BookingRepository(db)
    payment_repo = PaymentRepository(db)

    total_events = await event_repo.count()
    total_bookings = await booking_repo.count()
    total_revenue = await payment_repo.total_revenue()

    return {
        "total_events": total_events,
        "total_bookings": total_bookings,
        "total_revenue": total_revenue,
    }


@router.get("/users", response_model=list[UserResponse])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    current_user=Depends(require_role(UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    """List all users (Admin only)."""
    service = UserService(db)
    result = await service.list_users(skip=skip, limit=limit)
    return result["users"]


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: UUID,
    current_user=Depends(require_role(UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    """Delete a user (Admin only)."""
    service = UserService(db)
    await service.delete_user(user_id)
