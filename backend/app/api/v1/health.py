from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.schemas.health import HealthStatus
from app.services.health_service import HealthService

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthStatus)
async def get_health(db: AsyncSession = Depends(get_async_db)) -> HealthStatus:
    return await HealthService(session=db).get_status()
