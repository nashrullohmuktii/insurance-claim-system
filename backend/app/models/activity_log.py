from datetime import datetime, timezone
from enum import Enum

from beanie import Document
from pydantic import BaseModel, Field
from pymongo import IndexModel


class ActivityAction(str, Enum):
    CLAIM_CREATED = "claim_created"
    CLAIM_SUBMITTED = "claim_submitted"
    CLAIM_REVIEWED = "claim_reviewed"
    CLAIM_APPROVED = "claim_approved"
    CLAIM_REJECTED = "claim_rejected"


class ActivityLog(Document):
    claim_id: str
    action: ActivityAction
    performed_by_id: str
    performed_by_name: str
    performed_by_role: str
    from_status: str | None = None
    to_status: str | None = None
    notes: str | None = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "activity_logs"
        indexes = [
            IndexModel([("claim_id", 1), ("timestamp", -1)]),
        ]


class ActivityLogResponse(BaseModel):
    id: str
    claim_id: str
    action: ActivityAction
    performed_by_id: str
    performed_by_name: str
    performed_by_role: str
    from_status: str | None
    to_status: str | None
    notes: str | None
    timestamp: datetime

    @classmethod
    def from_doc(cls, log: ActivityLog) -> "ActivityLogResponse":
        return cls(
            id=str(log.id),
            claim_id=log.claim_id,
            action=log.action,
            performed_by_id=log.performed_by_id,
            performed_by_name=log.performed_by_name,
            performed_by_role=log.performed_by_role,
            from_status=log.from_status,
            to_status=log.to_status,
            notes=log.notes,
            timestamp=log.timestamp,
        )
