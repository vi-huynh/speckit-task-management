import logging

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.schemas.auth import (
    RegisterRequest,
    RegisterResponse,
    VerifyEmailRequest,
    VerifyEmailResponse,
)
from app.services.user_service import (
    DuplicateEmailError,
    InvalidTokenError,
    TokenExpiredError,
    UserService,
)

router = APIRouter(prefix="/auth", tags=["auth"])

logger = logging.getLogger(__name__)


async def _dispatch_verification_email(email: str, token: str) -> None:
    # Real transport (SMTP/provider API) is deferred per research.md; logging
    # stands in as the send confirmation for this feature's scope.
    logger.info("Verification email sent to %s (token=%s)", email, token)


class _BackgroundEmailSender:
    """Schedules the actual send via BackgroundTasks so register() never awaits I/O."""

    def __init__(self, background_tasks: BackgroundTasks):
        self._background_tasks = background_tasks

    async def send_verification_email(self, email: str, token: str) -> None:
        self._background_tasks.add_task(_dispatch_verification_email, email, token)


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_async_db),
) -> RegisterResponse:
    service = UserService(session=db, email_sender=_BackgroundEmailSender(background_tasks))
    try:
        user = await service.register(
            email=payload.email,
            password=payload.password,
            first_name=payload.first_name,
            last_name=payload.last_name,
            company_name=payload.company_name,
        )
    except DuplicateEmailError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))

    return RegisterResponse(id=user.id, email=user.email, status=user.status)


class _NoopEmailSender:
    """verify-email never sends mail; only register does."""

    async def send_verification_email(self, email: str, token: str) -> None:
        return None


@router.post("/verify-email", response_model=VerifyEmailResponse)
async def verify_email(
    payload: VerifyEmailRequest,
    db: AsyncSession = Depends(get_async_db),
) -> VerifyEmailResponse:
    service = UserService(session=db, email_sender=_NoopEmailSender())
    try:
        user = await service.verify_email(payload.token)
    except TokenExpiredError as exc:
        raise HTTPException(status_code=status.HTTP_410_GONE, detail=str(exc))
    except InvalidTokenError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))

    return VerifyEmailResponse(status=user.status, message="Your account has been verified.")
