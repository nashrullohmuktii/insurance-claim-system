from fastapi import APIRouter, Depends, status, Request
from app.core.rate_limit import limiter

from app.core.dependencies import get_current_user
from app.models.user import TokenResponse, UserRegisterRequest, UserLoginRequest, UserResponse, TokenRefreshRequest
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(request: UserRegisterRequest):
    """Register a new user account."""
    service = AuthService()
    user = await service.register(request)
    return UserResponse.from_doc(user)


@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
async def login(request: Request, payload: UserLoginRequest):
    """Authenticate and receive a JWT access token."""
    service = AuthService()
    return await service.login(payload)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(payload: TokenRefreshRequest):
    """Receive a new Access Token from a valid Refresh Token."""
    service = AuthService()
    return await service.refresh_token(payload)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user=Depends(get_current_user)):
    """Get the currently authenticated user's profile."""
    return UserResponse.from_doc(current_user)
