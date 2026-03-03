import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import HTTPException

from app.models.user import User, UserRegisterRequest, UserLoginRequest, UserRole
from app.core.security import hash_password


def make_user(role: UserRole = UserRole.USER) -> MagicMock:
    user = MagicMock(spec=User)
    user.id = "user123"
    user.email = "test@example.com"
    user.full_name = "Test User"
    user.role = role
    user.is_active = True
    user.hashed_password = hash_password("password123")
    return user


@pytest.mark.asyncio
class TestAuthServiceRegister:
    @patch("app.services.auth_service.UserRepository")
    async def test_register_success(self, MockRepo):
        from app.services.auth_service import AuthService

        mock_repo = AsyncMock()
        MockRepo.return_value = mock_repo
        mock_repo.find_by_email.return_value = None

        new_user = make_user()
        mock_repo.create.return_value = new_user

        service = AuthService()
        request = UserRegisterRequest(
            email="new@example.com",
            full_name="New User",
            password="secure123",
            role=UserRole.USER,
        )
        result = await service.register(request)
        mock_repo.create.assert_called_once()
        assert result == new_user

    @patch("app.services.auth_service.UserRepository")
    async def test_register_duplicate_email_raises_409(self, MockRepo):
        from app.services.auth_service import AuthService

        mock_repo = AsyncMock()
        MockRepo.return_value = mock_repo
        mock_repo.find_by_email.return_value = make_user()  # user already exists

        service = AuthService()
        request = UserRegisterRequest(
            email="existing@example.com",
            full_name="Existing",
            password="pass",
        )

        with pytest.raises(HTTPException) as exc_info:
            await service.register(request)
        assert exc_info.value.status_code == 409


@pytest.mark.asyncio
class TestAuthServiceLogin:
    @patch("app.services.auth_service.UserRepository")
    async def test_login_success_returns_token(self, MockRepo):
        from app.services.auth_service import AuthService

        mock_repo = AsyncMock()
        MockRepo.return_value = mock_repo

        user = make_user()
        mock_repo.find_by_email.return_value = user

        service = AuthService()
        request = UserLoginRequest(email="test@example.com", password="password123")
        result = await service.login(request)

        assert result.access_token is not None
        assert result.token_type == "bearer"

    @patch("app.services.auth_service.UserRepository")
    async def test_login_wrong_password_raises_401(self, MockRepo):
        from app.services.auth_service import AuthService

        mock_repo = AsyncMock()
        MockRepo.return_value = mock_repo

        user = make_user()
        mock_repo.find_by_email.return_value = user

        service = AuthService()
        request = UserLoginRequest(email="test@example.com", password="wrongpassword")

        with pytest.raises(HTTPException) as exc_info:
            await service.login(request)
        assert exc_info.value.status_code == 401

    @patch("app.services.auth_service.UserRepository")
    async def test_login_nonexistent_user_raises_401(self, MockRepo):
        from app.services.auth_service import AuthService

        mock_repo = AsyncMock()
        MockRepo.return_value = mock_repo
        mock_repo.find_by_email.return_value = None

        service = AuthService()
        request = UserLoginRequest(email="ghost@example.com", password="pass")

        with pytest.raises(HTTPException) as exc_info:
            await service.login(request)
        assert exc_info.value.status_code == 401
