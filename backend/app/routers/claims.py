from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.dependencies import get_current_user, require_role
from app.models.claim import ClaimCreateRequest, ClaimDecideRequest, ClaimResponse, PaginatedResponse, ClaimReviewRequest, ClaimUpdateRequest
from app.models.user import UserRole
from app.services.claim_service import ClaimService

router = APIRouter(prefix="/claims", tags=["Claims"])


@router.post("", response_model=ClaimResponse, status_code=status.HTTP_201_CREATED)
async def create_claim(
    request: ClaimCreateRequest,
    current_user=Depends(require_role(UserRole.USER)),
):
    """User: Create a new insurance claim (starts as draft)."""
    service = ClaimService()
    claim = await service.create_claim(request, current_user)
    return ClaimResponse.from_doc(claim)


@router.get("", response_model=PaginatedResponse[ClaimResponse])
async def list_claims(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    current_user=Depends(get_current_user),
):
    """
    List claims filtered by role (Paginated):
    - User: own claims only
    - Verifier: submitted claims
    - Approver: reviewed claims
    """
    service = ClaimService()
    claims, total = await service.get_claims_for_user(current_user, skip, limit)
    return PaginatedResponse(
        items=[ClaimResponse.from_doc(c) for c in claims],
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get("/{claim_id}", response_model=ClaimResponse)
async def get_claim(
    claim_id: str,
    current_user=Depends(get_current_user),
):
    """Get a single claim's details."""
    service = ClaimService()
    claim = await service.get_claim_detail(claim_id, current_user)
    return ClaimResponse.from_doc(claim)


@router.put("/{claim_id}", response_model=ClaimResponse)
async def update_claim(
    claim_id: str,
    request: ClaimUpdateRequest,
    current_user=Depends(require_role(UserRole.USER)),
):
    """User: Update a draft claim's details."""
    service = ClaimService()
    claim = await service.update_claim(claim_id, request, current_user)
    return ClaimResponse.from_doc(claim)


@router.patch("/{claim_id}/submit", response_model=ClaimResponse)
async def submit_claim(
    claim_id: str,
    current_user=Depends(require_role(UserRole.USER)),
):
    """User: Submit a draft claim (draft → submitted)."""
    service = ClaimService()
    claim = await service.submit_claim(claim_id, current_user)
    return ClaimResponse.from_doc(claim)


@router.patch("/{claim_id}/review", response_model=ClaimResponse)
async def review_claim(
    claim_id: str,
    request: ClaimReviewRequest,
    current_user=Depends(require_role(UserRole.VERIFIER)),
):
    """Verifier: Mark a submitted claim as reviewed (submitted → reviewed)."""
    service = ClaimService()
    claim = await service.review_claim(claim_id, current_user, notes=request.notes)
    return ClaimResponse.from_doc(claim)


@router.patch("/{claim_id}/decide", response_model=ClaimResponse)
async def decide_claim(
    claim_id: str,
    request: ClaimDecideRequest,
    current_user=Depends(require_role(UserRole.APPROVER)),
):
    """Approver: Approve or reject a reviewed claim (reviewed → approved/rejected)."""
    service = ClaimService()
    claim = await service.decide_claim(claim_id, request, current_user)
    return ClaimResponse.from_doc(claim)
