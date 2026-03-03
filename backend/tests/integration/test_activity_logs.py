"""
Integration tests: Activity Log
Verifies that logs are written for every status change
and that the GET /claims/{id}/logs endpoint returns them correctly.
"""
import pytest


def hdrs(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


async def _full_flow(client) -> tuple[str, str, str, str]:
    """Register all roles, create a claim, and return (cid, user_token, ver_token, app_token)."""
    from tests.integration.conftest import register_and_login

    user_token = await register_and_login(client, "u@log.com", "pw", "user")
    ver_token = await register_and_login(client, "v@log.com", "pw", "verifier")
    app_token = await register_and_login(client, "a@log.com", "pw", "approver")

    cr = await client.post(
        "/claims",
        json={"title": "Log Test Claim", "description": "For log tests", "claimant_amount": 9999},
        headers=hdrs(user_token),
    )
    assert cr.status_code == 201
    cid = cr.json()["id"]
    return cid, user_token, ver_token, app_token


@pytest.mark.asyncio
class TestActivityLog:
    async def test_log_created_on_claim_creation(self, client):
        cid, user_token, _, __ = await _full_flow(client)

        resp = await client.get(f"/claims/{cid}/logs", headers=hdrs(user_token))
        assert resp.status_code == 200
        logs = resp.json()

        assert len(logs) == 1
        assert logs[0]["action"] == "claim_created"
        assert logs[0]["to_status"] == "draft"
        assert logs[0]["from_status"] is None

    async def test_log_written_on_submit(self, client):
        cid, user_token, _, __ = await _full_flow(client)

        await client.patch(f"/claims/{cid}/submit", headers=hdrs(user_token))

        resp = await client.get(f"/claims/{cid}/logs", headers=hdrs(user_token))
        logs = resp.json()

        assert len(logs) == 2
        submit_log = next(l for l in logs if l["action"] == "claim_submitted")
        assert submit_log["from_status"] == "draft"
        assert submit_log["to_status"] == "submitted"
        assert submit_log["performed_by_role"] == "user"

    async def test_log_written_on_review(self, client):
        cid, user_token, ver_token, _ = await _full_flow(client)

        await client.patch(f"/claims/{cid}/submit", headers=hdrs(user_token))
        await client.patch(
            f"/claims/{cid}/review",
            json={"notes": "Verified OK"},
            headers=hdrs(ver_token),
        )

        resp = await client.get(f"/claims/{cid}/logs", headers=hdrs(user_token))
        logs = resp.json()

        assert len(logs) == 3
        review_log = next(l for l in logs if l["action"] == "claim_reviewed")
        assert review_log["from_status"] == "submitted"
        assert review_log["to_status"] == "reviewed"
        assert review_log["performed_by_role"] == "verifier"
        assert review_log["notes"] == "Verified OK"

    async def test_log_written_on_approve(self, client):
        cid, user_token, ver_token, app_token = await _full_flow(client)

        await client.patch(f"/claims/{cid}/submit", headers=hdrs(user_token))
        await client.patch(f"/claims/{cid}/review", json={"notes": None}, headers=hdrs(ver_token))
        await client.patch(
            f"/claims/{cid}/decide",
            json={"decision": "approved", "notes": "Looks good"},
            headers=hdrs(app_token),
        )

        resp = await client.get(f"/claims/{cid}/logs", headers=hdrs(user_token))
        logs = resp.json()

        assert len(logs) == 4
        approve_log = next(l for l in logs if l["action"] == "claim_approved")
        assert approve_log["from_status"] == "reviewed"
        assert approve_log["to_status"] == "approved"
        assert approve_log["performed_by_role"] == "approver"
        assert approve_log["notes"] == "Looks good"

    async def test_log_written_on_reject(self, client):
        cid, user_token, ver_token, app_token = await _full_flow(client)

        await client.patch(f"/claims/{cid}/submit", headers=hdrs(user_token))
        await client.patch(f"/claims/{cid}/review", json={"notes": None}, headers=hdrs(ver_token))
        await client.patch(
            f"/claims/{cid}/decide",
            json={"decision": "rejected", "notes": "Fraud detected"},
            headers=hdrs(app_token),
        )

        resp = await client.get(f"/claims/{cid}/logs", headers=hdrs(user_token))
        logs = resp.json()

        reject_log = next(l for l in logs if l["action"] == "claim_rejected")
        assert reject_log["to_status"] == "rejected"
        assert reject_log["notes"] == "Fraud detected"

    async def test_logs_endpoint_requires_auth(self, client):
        from tests.integration.conftest import register_and_login

        token = await register_and_login(client, "tmp@log.com", "pw", "user")
        cr = await client.post(
            "/claims",
            json={"title": "T", "description": "D", "claimant_amount": 1},
            headers={"Authorization": f"Bearer {token}"},
        )
        cid = cr.json()["id"]

        resp = await client.get(f"/claims/{cid}/logs")
        # FastAPI HTTPBearer returns 403 or 401 depending on version
        assert resp.status_code in (401, 403)
