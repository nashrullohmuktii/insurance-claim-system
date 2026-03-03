"""
Integration test fixtures.

Uses `mongomock_motor` as an in-memory MongoDB replacement so no
real database is required. The FastAPI lifespan startup (init_db) is
overridden to initialise Beanie against the mock client.
"""
from __future__ import annotations

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from mongomock_motor import AsyncMongoMockClient

from app.main import app
from app.models.activity_log import ActivityLog
from app.models.claim import Claim
from app.models.user import User


@pytest_asyncio.fixture(autouse=True)
async def mock_db():
    """
    Initialise Beanie against an in-memory mongomock database.
    Each test gets a fresh client so state never leaks between tests.
    """
    from beanie import init_beanie

    client = AsyncMongoMockClient()
    await init_beanie(
        database=client["test_insurance"],
        document_models=[User, Claim, ActivityLog],
    )
    yield
    # Drop all collections after each test
    db = client["test_insurance"]
    for col in await db.list_collection_names():
        await db.drop_collection(col)
    client.close()


@pytest_asyncio.fixture
async def client():
    """AsyncClient bound to the FastAPI app (no real HTTP server needed)."""
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


# ---------------------------------------------------------------------------
# Convenience helpers — register + login in one call
# ---------------------------------------------------------------------------

async def register_and_login(client: AsyncClient, email: str, password: str, role: str) -> str:
    """
    Register a user then login and return the JWT access token.
    """
    reg_resp = await client.post(
        "/auth/register",
        json={"email": email, "full_name": f"Test {role.title()}", "password": password, "role": role},
    )
    assert reg_resp.status_code == 201, reg_resp.text

    login_resp = await client.post(
        "/auth/login",
        json={"email": email, "password": password},
    )
    assert login_resp.status_code == 200, login_resp.text
    return login_resp.json()["access_token"]


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}
