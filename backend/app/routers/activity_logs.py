from typing import List

from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.models.activity_log import ActivityLogResponse
from app.repositories.activity_log_repository import ActivityLogRepository

router = APIRouter(prefix="/claims", tags=["Activity Logs"])


@router.get("/{claim_id}/logs", response_model=List[ActivityLogResponse])
async def get_claim_logs(
    claim_id: str,
    current_user=Depends(get_current_user),
):
    """Get the activity log timeline for a specific claim."""
    repo = ActivityLogRepository()
    logs = await repo.find_by_claim(claim_id)
    return [ActivityLogResponse.from_doc(log) for log in logs]
