from typing import Protocol

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    generate_token,
    hash_password,
    is_token_valid,
    new_token_expiry,
)
from app.models.user import User, UserStatus
from app.models.verification_token import VerificationToken


class DuplicateEmailError(Exception):
    """Raised when registering with an email that already exists."""


class InvalidTokenError(Exception):
    """Raised when a verification token is unrecognized or already used."""


class TokenExpiredError(Exception):
    """Raised when a verification token has passed its expiry."""


class UnverifiedAccountError(Exception):
    """Raised when a pending_verification account attempts authenticated access."""


class EmailSender(Protocol):
    async def send_verification_email(self, email: str, token: str) -> None: ...


class UserService:
    def __init__(self, session: AsyncSession, email_sender: EmailSender):
        self._session = session
        self._email_sender = email_sender

    async def register(
        self,
        email: str,
        password: str,
        first_name: str,
        last_name: str,
        company_name: str,
    ) -> User:
        normalized_email = email.lower()

        existing = await self._get_user_by_email(normalized_email)
        if existing is not None:
            raise DuplicateEmailError("An account with this email already exists.")

        user = User(
            email=normalized_email,
            hashed_password=hash_password(password),
            first_name=first_name,
            last_name=last_name,
            company_name=company_name,
            status=UserStatus.PENDING_VERIFICATION,
        )
        self._session.add(user)
        await self._session.flush()

        token = VerificationToken(
            token=generate_token(),
            user_id=user.id,
            expires_at=new_token_expiry(),
        )
        self._session.add(token)
        await self._session.commit()
        await self._session.refresh(user)

        await self._email_sender.send_verification_email(user.email, token.token)

        return user

    async def verify_email(self, token_value: str) -> User:
        token = await self._get_token_by_value(token_value)
        if token is None:
            raise InvalidTokenError("This verification link is invalid.")

        user = await self._session.get(User, token.user_id)

        if user.status == UserStatus.ACTIVE:
            return user

        if not is_token_valid(token.expires_at):
            raise TokenExpiredError("This verification link has expired.")

        user.status = UserStatus.ACTIVE
        await self._session.commit()
        await self._session.refresh(user)
        return user

    def ensure_active(self, user: User) -> None:
        if user.status != UserStatus.ACTIVE:
            raise UnverifiedAccountError(
                "Please confirm your email address before accessing this resource."
            )

    async def _get_user_by_email(self, normalized_email: str) -> User | None:
        result = await self._session.execute(
            select(User).where(func.lower(User.email) == normalized_email)
        )
        return result.scalar_one_or_none()

    async def _get_token_by_value(self, token_value: str) -> VerificationToken | None:
        result = await self._session.execute(
            select(VerificationToken).where(VerificationToken.token == token_value)
        )
        return result.scalar_one_or_none()
