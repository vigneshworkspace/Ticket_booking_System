from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserResponse, UserUpdate
from app.exceptions.custom_exceptions import NotFoundException


class UserService:
    def __init__(self, db: AsyncSession):
        self.user_repo = UserRepository(db)

    async def get_user(self, user_id: UUID) -> UserResponse:
        """Get a user by ID."""
        user = await self.user_repo.get_by_id(str(user_id))
        if not user:
            raise NotFoundException(detail="User not found")
        return UserResponse.model_validate(user)

    async def update_user(self, user_id: UUID, data: UserUpdate) -> UserResponse:
        """Update user profile."""
        user = await self.user_repo.get_by_id(str(user_id))
        if not user:
            raise NotFoundException(detail="User not found")

        if data.full_name is not None:
            user.full_name = data.full_name
        if data.email is not None:
            user.email = data.email

        updated = await self.user_repo.update(user)
        return UserResponse.model_validate(updated)

    async def list_users(self, skip: int = 0, limit: int = 100):
        """List all users (admin)."""
        users = await self.user_repo.get_all(skip=skip, limit=limit)
        total = await self.user_repo.count()
        return {
            "users": [UserResponse.model_validate(u) for u in users],
            "total": total,
        }

    async def delete_user(self, user_id: UUID) -> None:
        """Delete a user (admin)."""
        user = await self.user_repo.get_by_id(str(user_id))
        if not user:
            raise NotFoundException(detail="User not found")
        await self.user_repo.delete(user)
