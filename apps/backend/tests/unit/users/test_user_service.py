import pytest

from backend.core.models import PagedResult, PaginationParams
from backend.core.security import verify_password
from backend.modules.users.domain.commands import UserCreate, UserUpdate
from backend.modules.users.domain.exceptions import (
    InvalidCurrentPasswordError,
    RoleNotFoundError,
    UsernameAlreadyExistsError,
)
from backend.modules.users.domain.models import Role
from backend.modules.users.service import UserService
from tests.fakes import FakeRoleRepository, FakeUserRepository


def _service(roles: list[Role] | None = None) -> UserService:
    return UserService(FakeUserRepository(), FakeRoleRepository(roles))


async def test_create_user_hashes_password() -> None:
    service = _service()

    user = await service.create(
        UserCreate(username="jdoe", email="jdoe@example.com", password="s3cr3t12", roles=[])
    )

    assert user.id is not None
    assert user.password_hash != "s3cr3t12"
    assert verify_password("s3cr3t12", user.password_hash)


async def test_create_user_rejects_duplicate_username() -> None:
    service = _service()
    await service.create(UserCreate(username="jdoe", email=None, password="s3cr3t12", roles=[]))

    with pytest.raises(UsernameAlreadyExistsError):
        await service.create(UserCreate(username="jdoe", email=None, password="s3cr3t12", roles=[]))


async def test_create_user_rejects_unknown_role() -> None:
    service = _service()

    with pytest.raises(RoleNotFoundError):
        await service.create(
            UserCreate(username="jdoe", email=None, password="s3cr3t12", roles=["ghost"])
        )


async def test_create_user_assigns_existing_roles() -> None:
    service = _service([Role(id=1, name="viewer", permissions=["users:read"])])

    user = await service.create(
        UserCreate(username="jdoe", email=None, password="s3cr3t12", roles=["viewer"])
    )

    assert user.role_names == ["viewer"]
    assert user.permissions == ["users:read"]


async def test_create_user_stores_the_full_name() -> None:
    service = _service()

    user = await service.create(
        UserCreate(
            username="jdoe",
            email=None,
            password="s3cr3t12",
            full_name="Juan Doe",
            roles=[],
        )
    )

    assert user.full_name == "Juan Doe"


async def test_update_user_changes_the_full_name() -> None:
    service = _service()
    user = await service.create(
        UserCreate(username="jdoe", email=None, password="s3cr3t12", roles=[])
    )
    assert user.id is not None

    updated = await service.update(
        user.id, UserUpdate(full_name="Juan Doe"), is_admin=True
    )

    assert updated.full_name == "Juan Doe"


async def test_update_self_requires_current_password() -> None:
    service = _service()
    user = await service.create(
        UserCreate(username="jdoe", email=None, password="s3cr3t12", roles=[])
    )
    assert user.id is not None

    with pytest.raises(InvalidCurrentPasswordError):
        await service.update(
            user.id,
            UserUpdate(password="newpa55word", current_password="wrong"),
            is_admin=False,
        )


async def test_update_self_with_correct_current_password() -> None:
    service = _service()
    user = await service.create(
        UserCreate(username="jdoe", email=None, password="s3cr3t12", roles=[])
    )
    assert user.id is not None

    updated = await service.update(
        user.id,
        UserUpdate(password="newpa55word", current_password="s3cr3t12"),
        is_admin=False,
    )

    assert verify_password("newpa55word", updated.password_hash)


async def test_admin_update_does_not_require_current_password() -> None:
    service = _service()
    user = await service.create(
        UserCreate(username="jdoe", email=None, password="s3cr3t12", roles=[])
    )
    assert user.id is not None

    updated = await service.update(user.id, UserUpdate(password="newpa55word"), is_admin=True)

    assert verify_password("newpa55word", updated.password_hash)


async def test_delete_user_removes_the_record() -> None:
    service = _service()
    user = await service.create(
        UserCreate(username="jdoe", email=None, password="s3cr3t12", roles=[])
    )
    assert user.id is not None

    await service.delete(user.id)

    assert await service.list_users(
        name=None, pagination=PaginationParams(page=1, size=20)
    ) == PagedResult(items=[], total_items=0, page=1, size=20)


async def test_list_users_filters_by_name() -> None:
    service = _service()
    await service.create(UserCreate(username="jdoe", email=None, password="s3cr3t12", roles=[]))
    await service.create(UserCreate(username="asmith", email=None, password="s3cr3t12", roles=[]))

    result = await service.list_users(
        name="doe", pagination=PaginationParams(page=1, size=20)
    )

    assert result.total_items == 1
    assert [user.username for user in result.items] == ["jdoe"]


async def test_list_users_paginates() -> None:
    service = _service()
    for i in range(3):
        await service.create(
            UserCreate(username=f"user{i}", email=None, password="s3cr3t12", roles=[])
        )

    result = await service.list_users(name=None, pagination=PaginationParams(page=2, size=2))

    assert result.total_items == 3
    assert result.page == 2
    assert [user.username for user in result.items] == ["user2"]


async def test_list_roles_returns_roles_sorted_by_name() -> None:
    service = _service(
        [
            Role(id=2, name="viewer", permissions=["users:list"]),
            Role(id=1, name="admin", permissions=["*"]),
        ]
    )

    roles = await service.list_roles()

    assert [role.name for role in roles] == ["admin", "viewer"]
