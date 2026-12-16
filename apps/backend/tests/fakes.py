"""Repository fakes for service unit tests (no real I/O)."""

from datetime import UTC, datetime

from backend.core.exceptions import ResourceNotFoundError
from backend.core.models import PagedResult, PaginationParams
from backend.modules.users.domain.models import Role, User


class FakeRoleRepository:
    def __init__(self, roles: list[Role] | None = None) -> None:
        self._roles = {role.name: role for role in (roles or [])}

    async def find_by_names(self, names: list[str]) -> list[Role]:
        return [self._roles[name] for name in names if name in self._roles]

    async def get_by_name(self, name: str) -> Role | None:
        return self._roles.get(name)

    async def list_all(self) -> list[Role]:
        return sorted(self._roles.values(), key=lambda role: role.name)


class FakeUserRepository:
    def __init__(self) -> None:
        self._items: dict[int, User] = {}
        self._next_id = 1

    async def get_by_username(self, username: str) -> User | None:
        for user in self._items.values():
            if user.username == username:
                return user
        return None

    async def get_by_id(self, user_id: int) -> User | None:
        return self._items.get(user_id)

    async def list_users(
        self, *, name: str | None, pagination: PaginationParams
    ) -> PagedResult[User]:
        users = sorted(self._items.values(), key=lambda user: user.username)
        if name:
            users = [user for user in users if name.lower() in user.username.lower()]
        start = pagination.offset
        page_items = users[start : start + pagination.size]
        return PagedResult(
            items=page_items,
            total_items=len(users),
            page=pagination.page,
            size=pagination.size,
        )

    async def create(
        self,
        *,
        username: str,
        email: str | None,
        password_hash: str,
        roles: list[Role],
        full_name: str | None = None,
    ) -> User:
        now = datetime.now(UTC)
        user = User(
            id=self._next_id,
            username=username,
            full_name=full_name,
            email=email,
            password_hash=password_hash,
            is_active=True,
            roles=list(roles),
            created_at=now,
            updated_at=now,
        )
        self._items[user.id] = user
        self._next_id += 1
        return user

    async def update(
        self,
        user_id: int,
        *,
        email: str | None = None,
        password_hash: str | None = None,
        roles: list[Role] | None = None,
        full_name: str | None = None,
    ) -> User:
        user = self._items[user_id]
        updated = User(
            id=user.id,
            username=user.username,
            full_name=full_name if full_name is not None else user.full_name,
            email=email if email is not None else user.email,
            password_hash=password_hash if password_hash is not None else user.password_hash,
            is_active=user.is_active,
            roles=list(roles) if roles is not None else user.roles,
            created_at=user.created_at,
            updated_at=datetime.now(UTC),
        )
        self._items[user_id] = updated
        return updated

    async def delete(self, user_id: int) -> None:
        user = self._items.get(user_id)
        if user is None:
            raise ResourceNotFoundError(resource_id=user_id, resource_name="user")
        del self._items[user_id]

    async def deactivate(self, user_id: int) -> User:
        """Test helper: marks the user as inactive."""
        user = self._items[user_id]
        updated = User(
            id=user.id,
            username=user.username,
            full_name=user.full_name,
            email=user.email,
            password_hash=user.password_hash,
            is_active=False,
            roles=user.roles,
            created_at=user.created_at,
            updated_at=datetime.now(UTC),
        )
        self._items[user_id] = updated
        return updated

