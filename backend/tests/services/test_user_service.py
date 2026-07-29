from datetime import datetime, timedelta, timezone

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.database import Base
from app.models.user import UserStatus
from app.models.verification_token import VerificationToken  # noqa: F401 — registers table metadata
from app.services.user_service import (
    DuplicateEmailError,
    InvalidTokenError,
    TokenExpiredError,
    UnverifiedAccountError,
    UserService,
)


class _RecordingEmailSender:
    def __init__(self):
        self.sent_to = []

    async def send_verification_email(self, email: str, token: str) -> None:
        self.sent_to.append((email, token))


@pytest_asyncio.fixture
async def session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as db_session:
        yield db_session

    await engine.dispose()


@pytest.fixture
def email_sender():
    return _RecordingEmailSender()


def _make_service(session: AsyncSession, email_sender: _RecordingEmailSender) -> UserService:
    return UserService(session=session, email_sender=email_sender)


VALID_PAYLOAD = {
    "email": "Jane@Example.com",
    "password": "S3cur3-Pass!",
    "first_name": "Jane",
    "last_name": "Doe",
    "company_name": "Acme Inc.",
}


@pytest.mark.asyncio
async def test_register_persists_pending_user_and_sends_email(session, email_sender):
    service = _make_service(session, email_sender)

    user = await service.register(**VALID_PAYLOAD)

    assert user.status == UserStatus.PENDING_VERIFICATION
    assert user.email == VALID_PAYLOAD["email"].lower()
    assert email_sender.sent_to[0][0] == user.email


@pytest.mark.asyncio
async def test_register_rejects_duplicate_email_case_insensitive(session, email_sender):
    service = _make_service(session, email_sender)
    await service.register(**VALID_PAYLOAD)

    with pytest.raises(DuplicateEmailError):
        await service.register(**{**VALID_PAYLOAD, "email": "jane@example.com"})


@pytest.mark.asyncio
async def test_verify_email_activates_account_with_valid_token(session, email_sender):
    service = _make_service(session, email_sender)
    await service.register(**VALID_PAYLOAD)
    token = email_sender.sent_to[0][1]

    result = await service.verify_email(token)

    assert result.status == UserStatus.ACTIVE


@pytest.mark.asyncio
async def test_verify_email_rejects_expired_token(session, email_sender):
    service = _make_service(session, email_sender)
    await service.register(**VALID_PAYLOAD)
    token_value = email_sender.sent_to[0][1]

    token_row = await service._get_token_by_value(token_value)
    token_row.expires_at = datetime.now(timezone.utc) - timedelta(hours=1)
    await session.commit()

    with pytest.raises(TokenExpiredError):
        await service.verify_email(token_value)


@pytest.mark.asyncio
async def test_verify_email_rejects_unrecognized_token(session, email_sender):
    service = _make_service(session, email_sender)

    with pytest.raises(InvalidTokenError):
        await service.verify_email("not-a-real-token")


@pytest.mark.asyncio
async def test_verify_email_is_idempotent_for_already_active_account(session, email_sender):
    service = _make_service(session, email_sender)
    await service.register(**VALID_PAYLOAD)
    token = email_sender.sent_to[0][1]
    await service.verify_email(token)

    result = await service.verify_email(token)

    assert result.status == UserStatus.ACTIVE


@pytest.mark.asyncio
async def test_ensure_active_blocks_pending_verification_user(session, email_sender):
    service = _make_service(session, email_sender)
    user = await service.register(**VALID_PAYLOAD)

    with pytest.raises(UnverifiedAccountError):
        service.ensure_active(user)


@pytest.mark.asyncio
async def test_ensure_active_passes_through_active_user(session, email_sender):
    service = _make_service(session, email_sender)
    await service.register(**VALID_PAYLOAD)
    token = email_sender.sent_to[0][1]
    user = await service.verify_email(token)

    service.ensure_active(user)
