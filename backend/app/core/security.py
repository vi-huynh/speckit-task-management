import secrets
from datetime import datetime, timedelta, timezone

from passlib.context import CryptContext

VERIFICATION_TOKEN_TTL = timedelta(hours=24)

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return _pwd_context.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return _pwd_context.verify(password, hashed_password)


def generate_token() -> str:
    return secrets.token_urlsafe(32)


def new_token_expiry() -> datetime:
    return datetime.now(timezone.utc) + VERIFICATION_TOKEN_TTL


def is_token_valid(expires_at: datetime) -> bool:
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc) < expires_at
