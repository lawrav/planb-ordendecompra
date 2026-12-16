import re
from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, ConfigDict, EmailStr, Field

from backend.core.models import CoreModel, PagedResult
from backend.modules.users.domain.commands import UserCreate, UserUpdate
from backend.modules.users.domain.models import Role, User

USERNAME_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9._-]{2,29}$"
PASSWORD_MIN_LENGTH = 8
# bcrypt only uses the first 72 bytes of the password.
PASSWORD_MAX_LENGTH = 72
FULL_NAME_MAX_LENGTH = 150


def _validate_password_characters(value: str) -> str:
    has_letter = re.search(r"[A-Za-z]", value) is not None
    has_digit = re.search(r"\d", value) is not None
    has_whitespace = re.search(r"\s", value) is not None
    if not has_letter or not has_digit or has_whitespace:
        raise ValueError("must contain at least one letter and one number, and no spaces")
    return value


Password = Annotated[
    str,
    Field(min_length=PASSWORD_MIN_LENGTH, max_length=PASSWORD_MAX_LENGTH),
    AfterValidator(_validate_password_characters),
]


class TokenResponse(CoreModel):
    access_token: str
    token_type: str = "bearer"


class RoleResponse(CoreModel):
    name: str
    permissions: list[str]

    @classmethod
    def from_domain(cls, role: Role) -> "RoleResponse":
        return cls(name=role.name, permissions=role.permissions)


class RoleListResponse(CoreModel):
    items: list[RoleResponse]

    @classmethod
    def from_domain(cls, roles: list[Role]) -> "RoleListResponse":
        return cls(items=[RoleResponse.from_domain(role) for role in roles])


class UserCreateRequest(CoreModel):
    model_config = ConfigDict(extra="forbid")

    username: str = Field(pattern=USERNAME_PATTERN)
    email: EmailStr | None = None
    password: Password
    full_name: str | None = Field(default=None, max_length=FULL_NAME_MAX_LENGTH)
    roles: list[str] = Field(default_factory=list)

    def to_domain(self) -> UserCreate:
        return UserCreate(
            username=self.username,
            email=self.email,
            password=self.password,
            full_name=self.full_name.strip() if self.full_name else None,
            roles=self.roles,
        )


class UserUpdateRequest(CoreModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr | None = None
    password: Password | None = None
    current_password: str | None = None
    full_name: str | None = Field(default=None, max_length=FULL_NAME_MAX_LENGTH)
    roles: list[str] | None = None

    def to_domain(self) -> UserUpdate:
        # An empty full name clears it; when it is not sent the name is kept.
        return UserUpdate(
            email=self.email,
            password=self.password,
            current_password=self.current_password,
            full_name=(
                self.full_name.strip() if self.full_name is not None else None
            ),
            roles=self.roles,
        )


class UserResponse(CoreModel):
    id: int
    username: str
    full_name: str | None
    email: str | None
    roles: list[str]
    is_active: bool
    created_at: datetime

    @classmethod
    def from_domain(cls, user: User) -> "UserResponse":
        assert user.id is not None  # always persisted before responding
        return cls(
            id=user.id,
            username=user.username,
            full_name=user.full_name,
            email=user.email,
            roles=user.role_names,
            is_active=user.is_active,
            created_at=user.created_at,
        )


class UserPageResponse(CoreModel):
    items: list[UserResponse]
    total_items: int
    page: int
    size: int

    @classmethod
    def from_domain(cls, result: PagedResult[User]) -> "UserPageResponse":
        return cls(
            items=[UserResponse.from_domain(user) for user in result.items],
            total_items=result.total_items,
            page=result.page,
            size=result.size,
        )
