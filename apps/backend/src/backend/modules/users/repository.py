from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.exceptions import ResourceNotFoundError
from backend.core.logging import log
from backend.core.models import PagedResult, PaginationParams
from backend.modules.users.domain.models import Role, User
from backend.modules.users.orm import RoleORM, UserORM


class RoleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_by_names(self, names: list[str]) -> list[RoleORM]:
        if not names:
            return []
        stmt = select(RoleORM).where(RoleORM.name.in_(names))
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_name(self, name: str) -> RoleORM | None:
        stmt = select(RoleORM).where(RoleORM.name == name)
        return (await self._session.execute(stmt)).scalar_one_or_none()

    async def list_all(self) -> list[Role]:
        log.debug("user.repository.list_roles.start")
        stmt = select(RoleORM).order_by(RoleORM.name)
        orms = (await self._session.execute(stmt)).scalars().all()
        roles = [
            Role(id=orm.id, name=orm.name, permissions=orm.permissions) for orm in orms
        ]
        log.debug("user.repository.list_roles.end", returned=len(roles))
        return roles


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_username(self, username: str) -> User | None:
        stmt = select(UserORM).where(UserORM.username == username)
        orm = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._to_domain(orm) if orm is not None else None

    async def get_by_id(self, user_id: int) -> User | None:
        orm = await self._session.get(UserORM, user_id)
        return self._to_domain(orm) if orm is not None else None

    async def list_users(
        self, *, name: str | None, pagination: PaginationParams
    ) -> PagedResult[User]:
        log.debug(
            "user.repository.list_users.start",
            name=name,
            page=pagination.page,
            size=pagination.size,
        )
        stmt = select(UserORM)
        count_stmt = select(func.count()).select_from(UserORM)
        if name:
            name_filter = UserORM.username.ilike(f"%{name}%")
            stmt = stmt.where(name_filter)
            count_stmt = count_stmt.where(name_filter)

        total_items = (await self._session.execute(count_stmt)).scalar_one()
        stmt = (
            stmt.order_by(UserORM.username)
            .offset(pagination.offset)
            .limit(pagination.size)
        )
        orms = (await self._session.execute(stmt)).scalars().all()
        result = PagedResult(
            items=[self._to_domain(orm) for orm in orms],
            total_items=total_items,
            page=pagination.page,
            size=pagination.size,
        )
        log.debug(
            "user.repository.list_users.end",
            total_items=result.total_items,
            returned=len(result.items),
        )
        return result

    async def create(
        self,
        *,
        username: str,
        email: str | None,
        password_hash: str,
        roles: list[RoleORM],
        full_name: str | None = None,
    ) -> User:
        log.debug("user.repository.create", username=username)
        orm = UserORM(
            username=username,
            full_name=full_name,
            email=email,
            password_hash=password_hash,
            roles=roles,
        )
        self._session.add(orm)
        await self._session.commit()
        await self._session.refresh(orm, attribute_names=["roles"])
        return self._to_domain(orm)

    async def update(
        self,
        user_id: int,
        *,
        email: str | None = None,
        password_hash: str | None = None,
        roles: list[RoleORM] | None = None,
        full_name: str | None = None,
    ) -> User:
        log.debug("user.repository.update", user_id=user_id)
        orm = await self._session.get(UserORM, user_id)
        if orm is None:
            raise ResourceNotFoundError(resource_id=user_id, resource_name="user")
        if email is not None:
            orm.email = email
        if password_hash is not None:
            orm.password_hash = password_hash
        if full_name is not None:
            orm.full_name = full_name or None
        if roles is not None:
            orm.roles = roles
        self._session.add(orm)
        await self._session.commit()
        await self._session.refresh(orm)
        return self._to_domain(orm)

    async def delete(self, user_id: int) -> None:
        """Removes the user; the roles assigned to it go away with it."""
        log.debug("user.repository.delete", user_id=user_id)
        orm = await self._session.get(UserORM, user_id)
        if orm is None:
            raise ResourceNotFoundError(resource_id=user_id, resource_name="user")
        await self._session.delete(orm)
        await self._session.commit()

    @staticmethod
    def _to_domain(orm: UserORM) -> User:
        return User(
            id=orm.id,
            username=orm.username,
            full_name=orm.full_name,
            email=orm.email,
            password_hash=orm.password_hash,
            is_active=orm.is_active,
            roles=[
                Role(id=role.id, name=role.name, permissions=role.permissions)
                for role in orm.roles
            ],
            created_at=orm.created_at,
            updated_at=orm.updated_at,
        )
