import re
import uuid

from pydantic import BaseModel, EmailStr, field_validator

from app.models.user import UserStatus

_SPECIAL_CHARS = r"!@#$%^&*()_+\-=\[\]{}|;:,.<>?"
_PASSWORD_PATTERN = re.compile(rf"[{_SPECIAL_CHARS}]")


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    company_name: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters long.")
        if not _PASSWORD_PATTERN.search(value):
            raise ValueError("Password must include at least one special character.")
        return value

    @field_validator("first_name", "last_name", "company_name")
    @classmethod
    def validate_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("This field cannot be empty.")
        return cleaned


class RegisterResponse(BaseModel):
    id: uuid.UUID
    email: str
    status: UserStatus


class VerifyEmailRequest(BaseModel):
    token: str


class VerifyEmailResponse(BaseModel):
    status: UserStatus
    message: str
