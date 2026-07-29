from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.models.user import User
from app.services.user_service import UnverifiedAccountError, UserService


async def get_current_active_user(
    user: User,
    db: AsyncSession = Depends(get_async_db),
) -> User:
    """Enforces the verification gate on top of whatever resolves the current user.

    Note: this feature does not define the underlying identity-resolution
    mechanism (session/JWT) — that's a separate concern (see spec.md
    Assumptions). Callers wire their own "resolve current user" dependency
    upstream of this one and pass its result in as `user`.
    """
    service = UserService(session=db, email_sender=_NoopEmailSender())
    try:
        service.ensure_active(user)
    except UnverifiedAccountError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))
    return user


class _NoopEmailSender:
    async def send_verification_email(self, email: str, token: str) -> None:
        return None
