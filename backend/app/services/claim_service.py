from typing import List

from fastapi import HTTPException, status

from app.models.activity_log import ActivityLog, ActivityAction
from app.models.claim import Claim, ClaimCreateRequest, ClaimDecideRequest, ClaimStatus, ClaimUpdateRequest
from app.models.user import User, UserRole
from app.repositories.activity_log_repository import ActivityLogRepository
from app.repositories.claim_repository import ClaimRepository, ConflictError


class ClaimService:
    def __init__(self) -> None:
        self._repo = ClaimRepository()
        self._log_repo = ActivityLogRepository()

    async def create_claim(self, request: ClaimCreateRequest, owner: User) -> Claim:
        claim = Claim(
            title=request.title,
            description=request.description,
            claimant_amount=request.claimant_amount,
            owner_id=str(owner.id),
            owner_name=owner.full_name,
            owner_email=owner.email,
        )
        claim = await self._repo.create(claim)

        await self._log_repo.create(
            ActivityLog(
                claim_id=str(claim.id),
                action=ActivityAction.CLAIM_CREATED,
                performed_by_id=str(owner.id),
                performed_by_name=owner.full_name,
                performed_by_role=owner.role.value,
                to_status=ClaimStatus.DRAFT.value,
            )
        )
        return claim

    async def get_claims_for_user(self, current_user: User, skip: int = 0, limit: int = 10) -> tuple[List[Claim], int]:
        if current_user.role == UserRole.USER:
            return await self._repo.find_by_owner(str(current_user.id), skip, limit)
        elif current_user.role == UserRole.VERIFIER:
            return await self._repo.find_by_status(ClaimStatus.SUBMITTED, skip, limit)
        elif current_user.role == UserRole.APPROVER:
            return await self._repo.find_by_status(ClaimStatus.REVIEWED, skip, limit)
        return [], 0

    async def get_claim_detail(self, claim_id: str, current_user: User) -> Claim:
        claim = await self._repo.find_by_id(claim_id)
        if not claim:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Claim not found")

        # Access control: user can only see their own claims
        if current_user.role == UserRole.USER and claim.owner_id != str(current_user.id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

        return claim

    async def update_claim(self, claim_id: str, request: ClaimUpdateRequest, owner: User) -> Claim:
        claim = await self._repo.find_by_id(claim_id)
        if not claim:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Claim not found")
        if claim.owner_id != str(owner.id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
        if claim.status != ClaimStatus.DRAFT:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Only draft claims can be edited",
            )

        update_data = {}
        if request.title is not None:
            update_data["title"] = request.title
        if request.description is not None:
            update_data["description"] = request.description
        if request.claimant_amount is not None:
            update_data["claimant_amount"] = request.claimant_amount

        try:
            updated_claim = await self._repo.update_draft_atomic(
                claim_id=claim_id,
                current_version=request.version,
                update_data=update_data
            )
        except ConflictError as e:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(e),
            )

        return updated_claim

    async def submit_claim(self, claim_id: str, actor: User) -> Claim:
        """User transitions: draft → submitted"""
        claim = await self._repo.find_by_id(claim_id)
        if not claim:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Claim not found")
        if claim.owner_id != str(actor.id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
        if claim.status != ClaimStatus.DRAFT:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Cannot submit claim with status '{claim.status.value}'",
            )

        return await self._transition(
            claim=claim,
            new_status=ClaimStatus.SUBMITTED,
            action=ActivityAction.CLAIM_SUBMITTED,
            actor=actor,
        )

    async def review_claim(self, claim_id: str, actor: User, notes: str | None = None) -> Claim:
        """Verifier transitions: submitted → reviewed"""
        claim = await self._repo.find_by_id(claim_id)
        if not claim:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Claim not found")
        if claim.status != ClaimStatus.SUBMITTED:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Cannot review claim with status '{claim.status.value}'",
            )

        return await self._transition(
            claim=claim,
            new_status=ClaimStatus.REVIEWED,
            action=ActivityAction.CLAIM_REVIEWED,
            actor=actor,
            notes=notes,
        )

    async def decide_claim(self, claim_id: str, request: ClaimDecideRequest, actor: User) -> Claim:
        """Approver transitions: reviewed → approved | rejected"""
        if request.decision not in ("approved", "rejected"):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Decision must be 'approved' or 'rejected'",
            )

        claim = await self._repo.find_by_id(claim_id)
        if not claim:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Claim not found")
        if claim.status != ClaimStatus.REVIEWED:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Cannot decide claim with status '{claim.status.value}'",
            )

        new_status = ClaimStatus.APPROVED if request.decision == "approved" else ClaimStatus.REJECTED
        action = ActivityAction.CLAIM_APPROVED if new_status == ClaimStatus.APPROVED else ActivityAction.CLAIM_REJECTED

        return await self._transition(
            claim=claim,
            new_status=new_status,
            action=action,
            actor=actor,
            notes=request.notes,
        )

    async def _transition(
        self,
        claim: Claim,
        new_status: ClaimStatus,
        action: ActivityAction,
        actor: User,
        notes: str | None = None,
    ) -> Claim:
        from_status = claim.status

        try:
            updated_claim = await self._repo.transition_status(
                claim_id=str(claim.id),
                current_version=claim.version,
                current_status=from_status,
                new_status=new_status,
                notes=notes,
            )
        except ConflictError as e:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(e),
            )

        await self._log_repo.create(
            ActivityLog(
                claim_id=str(claim.id),
                action=action,
                performed_by_id=str(actor.id),
                performed_by_name=actor.full_name,
                performed_by_role=actor.role.value,
                from_status=from_status.value,
                to_status=new_status.value,
                notes=notes,
            )
        )

        return updated_claim
