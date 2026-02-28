from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth_schema import RegisterRequest, LoginRequest, TokenResponse
from app.core.security import hash_password, verify_password, create_access_token
from app.exceptions.custom_exceptions import ConflictException, UnauthorizedException


class AuthService:
    def __init__(self, db: AsyncSession):
        self.user_repo = UserRepository(db)

    async def register(self, request: RegisterRequest) -> User:
        """Register a new user."""
        # Check if email already exists
        existing_user = await self.user_repo.get_by_email(request.email)
        if existing_user:
            raise ConflictException(detail="Email already registered")

        # Create new user
        user = User(
            email=request.email,
            password_hash=hash_password(request.password),
            full_name=request.full_name,
            role=request.role.value,
        )
        return await self.user_repo.create(user)

    async def login(self, request: LoginRequest) -> TokenResponse:
        """Authenticate user and return JWT token."""
        user = await self.user_repo.get_by_email(request.email)
        if not user:
            raise UnauthorizedException(detail="Invalid email or password")

        if not verify_password(request.password, user.password_hash):
            raise UnauthorizedException(detail="Invalid email or password")

        # Create access token
        access_token = create_access_token(
            data={"sub": str(user.id), "role": user.role}
        )
        return TokenResponse(access_token=access_token)
