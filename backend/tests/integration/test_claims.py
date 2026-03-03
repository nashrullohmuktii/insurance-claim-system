"""
Integration tests: Full Claim Lifecycle
Covers end-to-end flow: create → submit → review → approve/reject
plus edge cases for each transition.
"""
import asyncio

import pytest


async def _setup_users(client):
    """Register all three roles and return their tokens."""
    from tests.integration.conftest import register_and_login

    user_token = await register_and_login(client, "user@test.com", "pw", "user")
    verifier_token = await register_and_login(client, "verifier@test.com", "pw", "verifier")
    approver_token = await register_and_login(client, "approver@test.com", "pw", "approver")
    return user_token, verifier_token, approver_token


def hdrs(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
class TestClaimCreate:
    async def test_user_can_create_claim(self, client):
        from tests.integration.conftest import register_and_login

        token = await register_and_login(client, "u@test.com", "pw", "user")
        resp = await client.post(
            "/claims",
            json={"title": "Hospital Bill", "description": "Emergency admission", "claimant_amount": 5000000},
            headers=hdrs(token),
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["status"] == "draft"
        assert data["title"] == "Hospital Bill"
        assert data["version"] == 0

    async def test_verifier_cannot_create_claim(self, client):
        from tests.integration.conftest import register_and_login

        token = await register_and_login(client, "v@test.com", "pw", "verifier")
        resp = await client.post(
            "/claims",
            json={"title": "Test", "description": "Desc", "claimant_amount": 100},
            headers=hdrs(token),
        )
        assert resp.status_code == 403

    async def test_approver_cannot_create_claim(self, client):
        from tests.integration.conftest import register_and_login

        token = await register_and_login(client, "a@test.com", "pw", "approver")
        resp = await client.post(
            "/claims",
            json={"title": "Test", "description": "Desc", "claimant_amount": 100},
            headers=hdrs(token),
        )
        assert resp.status_code == 403

    async def test_create_claim_missing_field_returns_422(self, client):
        from tests.integration.conftest import register_and_login

        token = await register_and_login(client, "u2@test.com", "pw", "user")
        resp = await client.post(
            "/claims",
            json={"title": "No amount"},
            headers=hdrs(token),
        )
        assert resp.status_code == 422


@pytest.mark.asyncio
class TestClaimListRBAC:
    async def test_user_sees_only_own_claims(self, client):
        user_token, verifier_token, _ = await _setup_users(client)

        # User creates a claim
        await client.post(
            "/claims",
            json={"title": "My Claim", "description": "Desc", "claimant_amount": 1000},
            headers=hdrs(user_token),
        )

        # User sees their own claim
        resp = await client.get("/claims", headers=hdrs(user_token))
        assert resp.status_code == 200
        claims = resp.json()
        assert len(claims) == 1
        assert claims[0]["title"] == "My Claim"

        # Verifier sees 0 (claim is still draft, not submitted)
        resp = await client.get("/claims", headers=hdrs(verifier_token))
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_verifier_sees_submitted_claims_only(self, client):
        user_token, verifier_token, _ = await _setup_users(client)

        # Create + submit
        cr = await client.post(
            "/claims",
            json={"title": "Claim A", "description": "Desc", "claimant_amount": 100},
            headers=hdrs(user_token),
        )
        claim_id = cr.json()["id"]
        await client.patch(f"/claims/{claim_id}/submit", headers=hdrs(user_token))

        resp = await client.get("/claims", headers=hdrs(verifier_token))
        assert resp.status_code == 200
        claims = resp.json()
        assert len(claims) == 1
        assert claims[0]["status"] == "submitted"

    async def test_approver_sees_reviewed_claims_only(self, client):
        user_token, verifier_token, approver_token = await _setup_users(client)

        cr = await client.post(
            "/claims",
            json={"title": "Claim B", "description": "Desc", "claimant_amount": 200},
            headers=hdrs(user_token),
        )
        claim_id = cr.json()["id"]
        await client.patch(f"/claims/{claim_id}/submit", headers=hdrs(user_token))
        await client.patch(f"/claims/{claim_id}/review", json={"notes": None}, headers=hdrs(verifier_token))

        resp = await client.get("/claims", headers=hdrs(approver_token))
        assert resp.status_code == 200
        claims = resp.json()
        assert len(claims) == 1
        assert claims[0]["status"] == "reviewed"


@pytest.mark.asyncio
class TestClaimLifecycle:
    """Full happy-path: draft → submitted → reviewed → approved"""

    async def test_full_lifecycle_approve(self, client):
        user_token, verifier_token, approver_token = await _setup_users(client)

        # 1. Create (draft)
        cr = await client.post(
            "/claims",
            json={"title": "Surgery Claim", "description": "Knee replacement", "claimant_amount": 25000000},
            headers=hdrs(user_token),
        )
        assert cr.status_code == 201
        claim = cr.json()
        assert claim["status"] == "draft"
        cid = claim["id"]

        # 2. Submit (draft → submitted)
        sr = await client.patch(f"/claims/{cid}/submit", headers=hdrs(user_token))
        assert sr.status_code == 200
        assert sr.json()["status"] == "submitted"
        assert sr.json()["version"] == 1

        # 3. Review (submitted → reviewed)
        rr = await client.patch(
            f"/claims/{cid}/review",
            json={"notes": "All documents verified"},
            headers=hdrs(verifier_token),
        )
        assert rr.status_code == 200
        assert rr.json()["status"] == "reviewed"
        assert rr.json()["notes"] == "All documents verified"
        assert rr.json()["version"] == 2

        # 4. Approve (reviewed → approved)
        ar = await client.patch(
            f"/claims/{cid}/decide",
            json={"decision": "approved", "notes": "Approved after review"},
            headers=hdrs(approver_token),
        )
        assert ar.status_code == 200
        assert ar.json()["status"] == "approved"
        assert ar.json()["version"] == 3

    async def test_full_lifecycle_reject(self, client):
        user_token, verifier_token, approver_token = await _setup_users(client)

        cr = await client.post(
            "/claims",
            json={"title": "Reject Me", "description": "Fraud suspected", "claimant_amount": 1},
            headers=hdrs(user_token),
        )
        cid = cr.json()["id"]

        await client.patch(f"/claims/{cid}/submit", headers=hdrs(user_token))
        await client.patch(f"/claims/{cid}/review", json={"notes": None}, headers=hdrs(verifier_token))

        rj = await client.patch(
            f"/claims/{cid}/decide",
            json={"decision": "rejected", "notes": "Insufficient documents"},
            headers=hdrs(approver_token),
        )
        assert rj.status_code == 200
        assert rj.json()["status"] == "rejected"


@pytest.mark.asyncio
class TestClaimStatusTransitionEdgeCases:
    async def test_cannot_submit_non_draft_claim(self, client):
        user_token, verifier_token, _ = await _setup_users(client)

        cr = await client.post(
            "/claims",
            json={"title": "T", "description": "D", "claimant_amount": 1},
            headers=hdrs(user_token),
        )
        cid = cr.json()["id"]
        await client.patch(f"/claims/{cid}/submit", headers=hdrs(user_token))

        # Submitting again should fail
        resp = await client.patch(f"/claims/{cid}/submit", headers=hdrs(user_token))
        assert resp.status_code == 422

    async def test_user_cannot_submit_another_users_claim(self, client):
        from tests.integration.conftest import register_and_login

        user1 = await register_and_login(client, "u1@test.com", "pw", "user")
        user2 = await register_and_login(client, "u2@test.com", "pw", "user")

        cr = await client.post(
            "/claims",
            json={"title": "Mine", "description": "D", "claimant_amount": 1},
            headers=hdrs(user1),
        )
        cid = cr.json()["id"]

        resp = await client.patch(f"/claims/{cid}/submit", headers=hdrs(user2))
        assert resp.status_code == 403

    async def test_verifier_cannot_review_draft_claim(self, client):
        user_token, verifier_token, _ = await _setup_users(client)

        cr = await client.post(
            "/claims",
            json={"title": "Draft", "description": "D", "claimant_amount": 1},
            headers=hdrs(user_token),
        )
        cid = cr.json()["id"]

        resp = await client.patch(f"/claims/{cid}/review", json={"notes": None}, headers=hdrs(verifier_token))
        assert resp.status_code == 422

    async def test_approver_cannot_decide_submitted_claim(self, client):
        user_token, _, approver_token = await _setup_users(client)

        cr = await client.post(
            "/claims",
            json={"title": "T", "description": "D", "claimant_amount": 1},
            headers=hdrs(user_token),
        )
        cid = cr.json()["id"]
        await client.patch(f"/claims/{cid}/submit", headers=hdrs(user_token))

        resp = await client.patch(
            f"/claims/{cid}/decide",
            json={"decision": "approved"},
            headers=hdrs(approver_token),
        )
        assert resp.status_code == 422

    async def test_invalid_decision_value_returns_422(self, client):
        user_token, verifier_token, approver_token = await _setup_users(client)

        cr = await client.post(
            "/claims",
            json={"title": "T", "description": "D", "claimant_amount": 1},
            headers=hdrs(user_token),
        )
        cid = cr.json()["id"]
        await client.patch(f"/claims/{cid}/submit", headers=hdrs(user_token))
        await client.patch(f"/claims/{cid}/review", json={"notes": None}, headers=hdrs(verifier_token))

        resp = await client.patch(
            f"/claims/{cid}/decide",
            json={"decision": "maybe"},
            headers=hdrs(approver_token),
        )
        assert resp.status_code == 422

    async def test_user_cannot_see_other_users_claim_detail(self, client):
        from tests.integration.conftest import register_and_login

        user1 = await register_and_login(client, "owner@test.com", "pw", "user")
        user2 = await register_and_login(client, "intruder@test.com", "pw", "user")

        cr = await client.post(
            "/claims",
            json={"title": "Secret", "description": "D", "claimant_amount": 1},
            headers=hdrs(user1),
        )
        cid = cr.json()["id"]

        resp = await client.get(f"/claims/{cid}", headers=hdrs(user2))
        assert resp.status_code == 403

    async def test_nonexistent_claim_returns_404(self, client):
        from tests.integration.conftest import register_and_login

        token = await register_and_login(client, "u@n.com", "pw", "user")
        resp = await client.get("/claims/000000000000000000000000", headers=hdrs(token))
        assert resp.status_code == 404


@pytest.mark.asyncio
class TestClaimUpdate:
    async def test_user_can_update_draft_claim(self, client):
        from tests.integration.conftest import register_and_login

        token = await register_and_login(client, "u@u.com", "pw", "user")
        cr = await client.post(
            "/claims",
            json={"title": "Old Title", "description": "D", "claimant_amount": 1000},
            headers=hdrs(token),
        )
        cid = cr.json()["id"]

        resp = await client.put(
            f"/claims/{cid}",
            json={"title": "New Title", "claimant_amount": 2000},
            headers=hdrs(token),
        )
        assert resp.status_code == 200
        assert resp.json()["title"] == "New Title"
        assert resp.json()["claimant_amount"] == 2000

    async def test_user_cannot_update_submitted_claim(self, client):
        from tests.integration.conftest import register_and_login

        token = await register_and_login(client, "u@x.com", "pw", "user")
        cr = await client.post(
            "/claims",
            json={"title": "T", "description": "D", "claimant_amount": 1},
            headers=hdrs(token),
        )
        cid = cr.json()["id"]
        await client.patch(f"/claims/{cid}/submit", headers=hdrs(token))

        resp = await client.put(
            f"/claims/{cid}",
            json={"title": "Changed"},
            headers=hdrs(token),
        )
        assert resp.status_code == 422
