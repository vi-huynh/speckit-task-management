from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import auth, health
from app.core.config import settings
from app.core.database import Base, engine
from app.models import user as _user  # noqa: F401 — registers table metadata
from app.models import verification_token as _verification_token  # noqa: F401

app = FastAPI(title="Task Management API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")


@app.on_event("startup")
async def create_tables() -> None:
    # No migration tool (e.g. Alembic) is in the prescribed stack yet; this
    # dev-time create_all keeps the scaffold runnable end-to-end.
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
