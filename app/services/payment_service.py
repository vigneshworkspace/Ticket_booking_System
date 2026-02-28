from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.payment import Payment
from app.repositories.payment_repository import PaymentRepository
from app.repositories.booking_repository import BookingRepository
from app.schemas.payment_schema import PaymentCreate, PaymentResponse
from app.exceptions.custom_exceptions import NotFoundException, BadRequestException
from app.utils.constants import PaymentStatus, BookingStatus


class PaymentService:
    def __init__(self, db: AsyncSession):
        self.payment_repo = PaymentRepository(db)
        self.booking_repo = BookingRepository(db)

    async def create_payment(self, data: PaymentCreate, user_id: UUID) -> PaymentResponse:
        """
        Process a payment for a booking.
        In a real system, this would integrate with a payment gateway.
        """
        # Verify booking exists and belongs to user
        booking = await self.booking_repo.get_by_id(data.booking_id)
        if not booking:
            raise NotFoundException(detail="Booking not found")

        if booking.user_id != user_id:
            raise BadRequestException(detail="You can only pay for your own bookings")

        if booking.status != BookingStatus.PENDING.value:
            raise BadRequestException(
                detail=f"Cannot pay for a booking with status: {booking.status}"
            )

        # Check if payment already exists
        existing_payment = await self.payment_repo.get_by_booking(data.booking_id)
        if existing_payment and existing_payment.status == PaymentStatus.SUCCESS.value:
            raise BadRequestException(detail="Payment already processed for this booking")

        # Simulate payment processing (always succeeds in this demo)
        payment = Payment(
            booking_id=data.booking_id,
            amount=data.amount,
            status=PaymentStatus.SUCCESS.value,
        )
        created_payment = await self.payment_repo.create(payment)

        return PaymentResponse.model_validate(created_payment)

    async def get_payment(self, payment_id: UUID) -> PaymentResponse:
        """Get payment details by ID."""
        payment = await self.payment_repo.get_by_id(payment_id)
        if not payment:
            raise NotFoundException(detail="Payment not found")
        return PaymentResponse.model_validate(payment)

    async def get_payment_by_booking(self, booking_id: UUID) -> PaymentResponse:
        """Get payment for a specific booking."""
        payment = await self.payment_repo.get_by_booking(booking_id)
        if not payment:
            raise NotFoundException(detail="Payment not found for this booking")
        return PaymentResponse.model_validate(payment)
