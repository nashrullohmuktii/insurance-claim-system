from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import close_db, init_db
from app.models.activity_log import ActivityLog
from app.models.claim import Claim
from app.models.user import User
from app.routers import auth, claims, activity_logs
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.core.rate_limit import limiter

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db([User, Claim, ActivityLog])
    yield
    await close_db()


app = FastAPI(
    title="Insurance Claim Approval System",
    description="API for managing insurance claims with role-based approval workflow",
    version="1.0.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(claims.router)
app.include_router(activity_logs.router)


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "service": "insurance-claim-api"}
