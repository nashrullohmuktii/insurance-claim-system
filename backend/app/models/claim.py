from datetime import datetime, timezone
from enum import Enum
from typing import Optional, Generic, TypeVar

T = TypeVar("T")

from beanie import Document
from pydantic import BaseModel, Field
from pymongo import IndexModel


class ClaimStatus(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    REVIEWED = "reviewed"
    APPROVED = "approved"
    REJECTED = "rejected"


class Claim(Document):
    title: str
    description: str
    claimant_amount: float
    status: ClaimStatus = ClaimStatus.DRAFT
    version: int = 0  # Used for optimistic locking

    owner_id: str  # Reference to User._id
    owner_name: str
    owner_email: str

    notes: Optional[str] = None  # Approver/Verifier notes

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "claims"
        indexes = [
            IndexModel([("owner_id", 1)]),
            IndexModel([("status", 1)]),
        ]


# ---- Valid Status Transitions ----
VALID_TRANSITIONS: dict[ClaimStatus, ClaimStatus] = {
    ClaimStatus.DRAFT: ClaimStatus.SUBMITTED,
    ClaimStatus.SUBMITTED: ClaimStatus.REVIEWED,
    ClaimStatus.REVIEWED: ClaimStatus.APPROVED,  # also REJECTED — handled in service
}


# ---- Request / Response Schemas ----

class ClaimCreateRequest(BaseModel):
    title: str
    description: str
    claimant_amount: float


class ClaimUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    claimant_amount: Optional[float] = None
    version: int


class ClaimDecideRequest(BaseModel):
    decision: str  # "approved" or "rejected"
    notes: Optional[str] = None


class ClaimReviewRequest(BaseModel):
    notes: Optional[str] = None


class ClaimResponse(BaseModel):
    id: str
    title: str
    description: str
    claimant_amount: float
    status: ClaimStatus
    version: int
    owner_id: str
    owner_name: str
    owner_email: str
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_doc(cls, claim: Claim) -> "ClaimResponse":
        return cls(
            id=str(claim.id),
            title=claim.title,
            description=claim.description,
            claimant_amount=claim.claimant_amount,
            status=claim.status,
            version=claim.version,
            owner_id=claim.owner_id,
            owner_name=claim.owner_name,
            owner_email=claim.owner_email,
            notes=claim.notes,
            created_at=claim.created_at,
            updated_at=claim.updated_at,
        )


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    skip: int
    limit: int
