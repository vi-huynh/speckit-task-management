from datetime import datetime, timezone

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.health import HealthStatus


class HealthService:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_status(self) -> HealthStatus:
        try:
            await self._session.execute(text("SELECT 1"))
        except Exception:
            return HealthStatus(
                status="degraded",
                database="unreachable",
                timestamp=datetime.now(timezone.utc),
            )

        return HealthStatus(
            status="ok",
            database="ok",
            timestamp=datetime.now(timezone.utc),
        )
