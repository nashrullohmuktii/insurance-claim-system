from typing import List

from app.models.activity_log import ActivityLog


class ActivityLogRepository:
    async def create(self, log: ActivityLog) -> ActivityLog:
        await log.insert()
        return log

    async def find_by_claim(self, claim_id: str) -> List[ActivityLog]:
        return (
            await ActivityLog.find(ActivityLog.claim_id == claim_id)
            .sort("timestamp")
            .to_list()
        )
