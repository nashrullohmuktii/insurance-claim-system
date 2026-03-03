from fastapi import HTTPException, status

from app.core.security import create_access_token, create_refresh_token, decode_access_token, hash_password, verify_password
from app.models.user import TokenResponse, User, UserLoginRequest, UserRegisterRequest, TokenRefreshRequest
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self) -> None:
        self._repo = UserRepository()

    async def register(self, request: UserRegisterRequest) -> User:
        existing = await self._repo.find_by_email(request.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered",
            )

        user = User(
            email=request.email,
            full_name=request.full_name,
            hashed_password=hash_password(request.password),
            role=request.role,
        )
        return await self._repo.create(user)

    async def login(self, request: UserLoginRequest) -> TokenResponse:
        user = await self._repo.find_by_email(request.email)
        if not user or not verify_password(request.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is disabled",
            )

        token = create_access_token(
            subject=str(user.id),
            extra_claims={"role": user.role.value, "email": user.email},
        )
        
        refresh_token = create_refresh_token(subject=str(user.id))

        return TokenResponse(
            access_token=token,
            refresh_token=refresh_token,
            user_id=str(user.id),
            role=user.role,
        )

    async def refresh_token(self, request: TokenRefreshRequest) -> TokenResponse:
        try:
            payload = decode_access_token(request.refresh_token)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="Invalid or expired refresh token"
            )

        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="Provided token is not a refresh token"
            )

        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="Invalid token subject"
            )

        user = await self._repo.find_by_id(user_id)
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, 
                detail="User account is inactive or disabled"
            )

        new_access_token = create_access_token(
            subject=str(user.id),
            extra_claims={"role": user.role.value, "email": user.email},
        )
        new_refresh_token = create_refresh_token(subject=str(user.id))

        return TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            user_id=str(user.id),
            role=user.role,
        )
