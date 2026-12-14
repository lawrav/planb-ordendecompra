from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.security import (
    CurrentTokenDep,  # noqa: F401 (re-exported for routers)
    TokenPayload,
    authorize,
)
from backend.db.session import get_db
from backend.modules.users.auth_service import AuthService
from backend.modules.users.repository import RoleRepository, UserRepository
from backend.modules.users.service import UserService

SessionDep = Annotated[AsyncSession, Depends(get_db)]


def get_user_repository(session: SessionDep) -> UserRepository:
    return UserRepository(session)


UserRepositoryDep = Annotated[UserRepository, Depends(get_user_repository)]


def get_role_repository(session: SessionDep) -> RoleRepository:
    return RoleRepository(session)


RoleRepositoryDep = Annotated[RoleRepository, Depends(get_role_repository)]


def get_user_service(
    repository: UserRepositoryDep, role_repository: RoleRepositoryDep
) -> UserService:
    return UserService(repository, role_repository)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]


def get_auth_service(repository: UserRepositoryDep) -> AuthService:
    return AuthService(repository)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


AdminTokenDep = Annotated[TokenPayload, Depends(authorize(has_roles=["admin"]))]

UsersListDep = Annotated[TokenPayload, Depends(authorize(has_permissions=["users:list"]))]

RolesListDep = Annotated[TokenPayload, Depends(authorize(has_permissions=["roles:list"]))]
