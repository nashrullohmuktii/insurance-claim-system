from datetime import datetime, timezone
from typing import List, Optional

from beanie import PydanticObjectId
from pymongo import ReturnDocument

from app.models.claim import Claim, ClaimStatus


class ConflictError(Exception):
    """Raised when optimistic locking detects a concurrent modification."""


class ClaimRepository:
    async def create(self, claim: Claim) -> Claim:
        await claim.insert()
        return claim

    async def find_by_id(self, claim_id: str) -> Optional[Claim]:
        try:
            oid = PydanticObjectId(claim_id)
        except Exception:
            return None
        return await Claim.get(oid)

    async def find_by_owner(self, owner_id: str, skip: int = 0, limit: int = 10) -> tuple[List[Claim], int]:
        query = Claim.find(Claim.owner_id == owner_id)
        total = await query.count()
        items = await query.sort("-created_at").skip(skip).limit(limit).to_list()
        return items, total

    async def find_by_status(self, status: ClaimStatus, skip: int = 0, limit: int = 10) -> tuple[List[Claim], int]:
        query = Claim.find(Claim.status == status)
        total = await query.count()
        items = await query.sort("-created_at").skip(skip).limit(limit).to_list()
        return items, total

    async def transition_status(
        self,
        claim_id: str,
        current_version: int,
        current_status: ClaimStatus,
        new_status: ClaimStatus,
        notes: Optional[str] = None,
    ) -> Claim:
        """
        Atomically transition claim status using optimistic locking.

        Filters on both `status` and `version` to ensure no concurrent
        request has already modified the document. If the filter matches
        nothing, it means another request won the race and we raise ConflictError.
        """
        try:
            oid = PydanticObjectId(claim_id)
        except Exception:
            raise ValueError("Invalid claim ID")

        collection = Claim.get_pymongo_collection()

        update_fields: dict = {
            "status": new_status.value,
            "version": current_version + 1,
            "updated_at": datetime.now(timezone.utc),
        }
        if notes is not None:
            update_fields["notes"] = notes

        result = await collection.find_one_and_update(
            {
                "_id": oid,
                "status": current_status.value,
                "version": current_version,
            },
            {"$set": update_fields},
            return_document=ReturnDocument.AFTER,
        )

        if result is None:
            raise ConflictError(
                "Claim status was already changed by another request. "
                "Please refresh and try again."
            )

        return Claim.model_validate(result)

    async def update(self, claim: Claim) -> Claim:
        claim.updated_at = datetime.now(timezone.utc)
        await claim.save()
        return claim

    async def update_draft_atomic(
        self,
        claim_id: str,
        current_version: int,
        update_data: dict,
    ) -> Claim:
        try:
            oid = PydanticObjectId(claim_id)
        except Exception:
            raise ValueError("Invalid claim ID")

        collection = Claim.get_pymongo_collection()
        
        update_fields: dict = {
            "version": current_version + 1,
            "updated_at": datetime.now(timezone.utc),
            **update_data
        }

        result = await collection.find_one_and_update(
            {"_id": oid, "version": current_version, "status": ClaimStatus.DRAFT.value},
            {"$set": update_fields},
            return_document=ReturnDocument.AFTER,
        )

        if result is None:
            raise ConflictError(
                "Claim was already modified by another request. "
                "Please refresh to get the latest version."
            )

        return Claim.model_validate(result)
