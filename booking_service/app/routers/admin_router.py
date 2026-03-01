from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from database.session import get_db
from core.dependencies import require_role
from repositories.event_repository import EventRepository
from repositories.booking_repository import BookingRepository
from repositories.payment_repository import PaymentRepository
from utils.constants import UserRole

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/reports")
async def get_reports(
    current_user=Depends(require_role(UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
):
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
