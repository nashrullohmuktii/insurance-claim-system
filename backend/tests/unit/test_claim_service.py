import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import HTTPException

from app.models.claim import ClaimCreateRequest, ClaimDecideRequest, ClaimReviewRequest, ClaimStatus, Claim
from app.models.user import User, UserRole
from app.models.activity_log import ActivityLog
from app.repositories.claim_repository import ConflictError


def make_user(role: UserRole = UserRole.USER, user_id: str = "user123") -> MagicMock:
    user = MagicMock(spec=User)
    user.id = user_id
    user.full_name = "Test User"
    user.email = "test@example.com"
    user.role = role
    return user


def make_claim(
    status: ClaimStatus = ClaimStatus.DRAFT,
    owner_id: str = "user123",
    version: int = 0,
    claim_id: str = "claim123",
) -> MagicMock:
    claim = MagicMock(spec=Claim)
    claim.id = claim_id
    claim.title = "Test Claim"
    claim.description = "Test"
    claim.claimant_amount = 1000.0
    claim.status = status
    claim.version = version
    claim.owner_id = owner_id
    return claim


@pytest.mark.asyncio
class TestClaimServiceCreate:
    @patch("app.services.claim_service.ClaimRepository")
    @patch("app.services.claim_service.ActivityLogRepository")
    async def test_create_claim_success(self, MockLogRepo, MockClaimRepo):
        from app.services.claim_service import ClaimService

        mock_claim_repo = AsyncMock()
        mock_log_repo = AsyncMock()
        MockClaimRepo.return_value = mock_claim_repo
        MockLogRepo.return_value = mock_log_repo

        new_claim = make_claim()
        mock_claim_repo.create.return_value = new_claim
        mock_log_repo.create.return_value = None

        service = ClaimService()
        user = make_user()
        request = ClaimCreateRequest(title="Test", description="Desc", claimant_amount=500.0)

        result = await service.create_claim(request, user)

        mock_claim_repo.create.assert_called_once()
        mock_log_repo.create.assert_called_once()
        assert result == new_claim


@pytest.mark.asyncio
class TestClaimServiceSubmit:
    @patch("app.services.claim_service.ClaimRepository")
    @patch("app.services.claim_service.ActivityLogRepository")
    async def test_submit_draft_claim_success(self, MockLogRepo, MockClaimRepo):
        from app.services.claim_service import ClaimService

        mock_claim_repo = AsyncMock()
        mock_log_repo = AsyncMock()
        MockClaimRepo.return_value = mock_claim_repo
        MockLogRepo.return_value = mock_log_repo

        claim = make_claim(status=ClaimStatus.DRAFT, owner_id="user123")
        submitted_claim = make_claim(status=ClaimStatus.SUBMITTED, owner_id="user123")

        mock_claim_repo.find_by_id.return_value = claim
        mock_claim_repo.transition_status.return_value = submitted_claim
        mock_log_repo.create.return_value = None

        service = ClaimService()
        user = make_user(role=UserRole.USER)

        result = await service.submit_claim("claim123", user)
        assert result == submitted_claim

    @patch("app.services.claim_service.ClaimRepository")
    @patch("app.services.claim_service.ActivityLogRepository")
    async def test_submit_wrong_owner_raises_403(self, MockLogRepo, MockClaimRepo):
        from app.services.claim_service import ClaimService

        mock_claim_repo = AsyncMock()
        MockClaimRepo.return_value = mock_claim_repo
        MockLogRepo.return_value = AsyncMock()

        claim = make_claim(status=ClaimStatus.DRAFT, owner_id="other_user")
        mock_claim_repo.find_by_id.return_value = claim

        service = ClaimService()
        user = make_user(role=UserRole.USER, user_id="user123")

        with pytest.raises(HTTPException) as exc_info:
            await service.submit_claim("claim123", user)
        assert exc_info.value.status_code == 403

    @patch("app.services.claim_service.ClaimRepository")
    @patch("app.services.claim_service.ActivityLogRepository")
    async def test_submit_non_draft_raises_422(self, MockLogRepo, MockClaimRepo):
        from app.services.claim_service import ClaimService

        mock_claim_repo = AsyncMock()
        MockClaimRepo.return_value = mock_claim_repo
        MockLogRepo.return_value = AsyncMock()

        claim = make_claim(status=ClaimStatus.SUBMITTED, owner_id="user123")
        mock_claim_repo.find_by_id.return_value = claim

        service = ClaimService()
        user = make_user()

        with pytest.raises(HTTPException) as exc_info:
            await service.submit_claim("claim123", user)
        assert exc_info.value.status_code == 422


@pytest.mark.asyncio
class TestClaimServiceDecide:
    @patch("app.services.claim_service.ClaimRepository")
    @patch("app.services.claim_service.ActivityLogRepository")
    async def test_invalid_decision_raises_422(self, MockLogRepo, MockClaimRepo):
        from app.services.claim_service import ClaimService

        MockClaimRepo.return_value = AsyncMock()
        MockLogRepo.return_value = AsyncMock()

        service = ClaimService()
        approver = make_user(role=UserRole.APPROVER)
        request = ClaimDecideRequest(decision="invalid_value")

        with pytest.raises(HTTPException) as exc_info:
            await service.decide_claim("claim123", request, approver)
        assert exc_info.value.status_code == 422

    @patch("app.services.claim_service.ClaimRepository")
    @patch("app.services.claim_service.ActivityLogRepository")
    async def test_decide_on_non_reviewed_raises_422(self, MockLogRepo, MockClaimRepo):
        from app.services.claim_service import ClaimService

        mock_claim_repo = AsyncMock()
        MockClaimRepo.return_value = mock_claim_repo
        MockLogRepo.return_value = AsyncMock()

        claim = make_claim(status=ClaimStatus.SUBMITTED)
        mock_claim_repo.find_by_id.return_value = claim

        service = ClaimService()
        approver = make_user(role=UserRole.APPROVER)
        request = ClaimDecideRequest(decision="approved")

        with pytest.raises(HTTPException) as exc_info:
            await service.decide_claim("claim123", request, approver)
        assert exc_info.value.status_code == 422

    @patch("app.services.claim_service.ClaimRepository")
    @patch("app.services.claim_service.ActivityLogRepository")
    async def test_race_condition_raises_409(self, MockLogRepo, MockClaimRepo):
        from app.services.claim_service import ClaimService

        mock_claim_repo = AsyncMock()
        MockClaimRepo.return_value = mock_claim_repo
        MockLogRepo.return_value = AsyncMock()

        claim = make_claim(status=ClaimStatus.REVIEWED)
        mock_claim_repo.find_by_id.return_value = claim
        mock_claim_repo.transition_status.side_effect = ConflictError("Already changed")

        service = ClaimService()
        approver = make_user(role=UserRole.APPROVER)
        request = ClaimDecideRequest(decision="approved")

        with pytest.raises(HTTPException) as exc_info:
            await service.decide_claim("claim123", request, approver)
        assert exc_info.value.status_code == 409
