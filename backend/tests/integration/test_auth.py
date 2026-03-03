"""
Integration tests: Authentication flow
- Register → duplicate email → login → /me → wrong password
"""
import pytest


@pytest.mark.asyncio
class TestAuthFlow:
    async def test_register_creates_user(self, client):
        resp = await client.post(
            "/auth/register",
            json={
                "email": "alice@example.com",
                "full_name": "Alice",
                "password": "secret123",
                "role": "user",
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["email"] == "alice@example.com"
        assert data["role"] == "user"
        assert "id" in data

    async def test_register_duplicate_email_returns_409(self, client):
        payload = {
            "email": "dup@example.com",
            "full_name": "Dup",
            "password": "pass",
            "role": "user",
        }
        await client.post("/auth/register", json=payload)
        resp = await client.post("/auth/register", json=payload)
        assert resp.status_code == 409

    async def test_login_success_returns_token(self, client):
        await client.post(
            "/auth/register",
            json={"email": "bob@example.com", "full_name": "Bob", "password": "pw", "role": "verifier"},
        )
        resp = await client.post(
            "/auth/login",
            json={"email": "bob@example.com", "password": "pw"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["role"] == "verifier"

    async def test_login_wrong_password_returns_401(self, client):
        await client.post(
            "/auth/register",
            json={"email": "carol@example.com", "full_name": "Carol", "password": "correct", "role": "user"},
        )
        resp = await client.post(
            "/auth/login",
            json={"email": "carol@example.com", "password": "wrong"},
        )
        assert resp.status_code == 401

    async def test_login_nonexistent_user_returns_401(self, client):
        resp = await client.post(
            "/auth/login",
            json={"email": "ghost@example.com", "password": "any"},
        )
        assert resp.status_code == 401

    async def test_get_me_returns_current_user(self, client):
        from tests.integration.conftest import register_and_login, auth_headers

        token = await register_and_login(client, "diana@example.com", "pw", "approver")
        resp = await client.get("/auth/me", headers=auth_headers(token))
        assert resp.status_code == 200
        assert resp.json()["email"] == "diana@example.com"
        assert resp.json()["role"] == "approver"

    async def test_get_me_without_token_returns_401(self, client):
        resp = await client.get("/auth/me")
        # FastAPI HTTPBearer raises 403 when no credentials header is present
        assert resp.status_code in (401, 403)

    async def test_get_me_with_invalid_token_returns_401(self, client):
        resp = await client.get("/auth/me", headers={"Authorization": "Bearer invalid.jwt.token"})
        assert resp.status_code == 401
