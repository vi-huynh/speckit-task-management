import pytest
from sqlalchemy.exc import OperationalError

from app.services.health_service import HealthService


class _OkSession:
    async def execute(self, *_args, **_kwargs):
        return None


class _FailingSession:
    async def execute(self, *_args, **_kwargs):
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))


@pytest.mark.asyncio
async def test_health_status_ok_when_database_reachable():
    service = HealthService(session=_OkSession())

    result = await service.get_status()

    assert result.status == "ok"
    assert result.database == "ok"
    assert result.timestamp is not None


@pytest.mark.asyncio
async def test_health_status_degraded_when_database_unreachable():
    service = HealthService(session=_FailingSession())

    result = await service.get_status()

    assert result.status == "degraded"
    assert result.database == "unreachable"
