"""Password hashing, JWT access tokens, and request authorization shared across modules."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Annotated

import bcrypt
import jwt
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from backend.core.config import settings
from backend.core.exceptions import AuthenticationError, AuthorizationError


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        # Malformed hash (e.g. empty bootstrap config): never authenticates.
        return False


@dataclass(frozen=True, slots=True)
class TokenPayload:
    user_id: int
    username: str
    full_name: str
    roles: list[str]
    permissions: list[str]


def create_access_token(
    *,
    user_id: int,
    username: str,
    full_name: str,
    roles: list[str],
    permissions: list[str],
) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "username": username,
        "full_name": full_name,
        "roles": roles,
        "permissions": permissions,
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt.access_token_expire_minutes),
    }
    return jwt.encode(
        payload, settings.jwt.secret_key, algorithm=settings.jwt.algorithm
    )


def decode_access_token(token: str) -> TokenPayload:
    try:
        payload = jwt.decode(
            token, settings.jwt.secret_key, algorithms=[settings.jwt.algorithm]
        )
    except jwt.PyJWTError as exc:
        raise AuthenticationError("Invalid or expired access token") from exc
    return TokenPayload(
        user_id=int(payload["sub"]),
        username=payload.get("username", ""),
        full_name=payload.get("full_name", ""),
        roles=payload.get("roles", []),
        permissions=payload.get("permissions", []),
    )


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/token")


def get_current_token(token: Annotated[str, Depends(oauth2_scheme)]) -> TokenPayload:
    return decode_access_token(token)


CurrentTokenDep = Annotated[TokenPayload, Depends(get_current_token)]


def has_permission(payload: TokenPayload, permission: str) -> bool:
    """Tells whether the token grants a permission, honouring the "*" wildcard."""
    return "*" in payload.permissions or permission in payload.permissions


def authorize(
    *, has_roles: list[str] | None = None, has_permissions: list[str] | None = None
):
    """Builds a dependency granting access if the caller has any of has_roles OR any of has_permissions."""
    if not has_roles and not has_permissions:
        raise ValueError("authorize requires has_roles and/or has_permissions")

    def check(token: CurrentTokenDep) -> TokenPayload:
        roles_ok = has_roles is not None and any(
            role in token.roles for role in has_roles
        )
        permissions_ok = has_permissions is not None and (
            "*" in token.permissions
            or any(permission in token.permissions for permission in has_permissions)
        )
        if not roles_ok and not permissions_ok:
            raise AuthorizationError(
                "You do not have permission to perform this action"
            )
        return token

    return check
