"""Ensures the default roles and the admin user exist on application startup."""

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.config import settings
from backend.core.logging import log
from backend.modules.users.orm import RoleORM, UserORM, user_roles_table

ADMIN_ROLE_NAME = "admin"
ADMIN_ROLE_PERMISSIONS = ["*"]

SALES_ROLE_NAME = "ventas"
# The sales role captures orders and consults the history; it cannot delete
# orders nor touch anything related to the users.
SALES_ROLE_PERMISSIONS = [
    "catalogs:list",
    "purchase_orders:create",
    "purchase_orders:find",
    "purchase_orders:list",
]


async def ensure_roles(session: AsyncSession) -> None:
    """Ensures the two roles of the application and removes any other one."""
    await _ensure_role(session, ADMIN_ROLE_NAME, ADMIN_ROLE_PERMISSIONS)
    await _ensure_role(session, SALES_ROLE_NAME, SALES_ROLE_PERMISSIONS)
    await _remove_other_roles(session)


async def ensure_admin_user(session: AsyncSession) -> None:
    """Creates the bootstrap admin account when nobody holds the admin role.

    The accounts of the team are seeded by a migration, and Javier holds the
    admin role, so the bootstrap account is only a safety net for a database
    that was migrated without that seed.
    """
    admin_role = await _ensure_role(session, ADMIN_ROLE_NAME, ADMIN_ROLE_PERMISSIONS)

    if not settings.admin.password_hash:
        log.warning("admin.bootstrap.skipped", reason="missing_password_hash")
        return

    stmt = select(user_roles_table.c.user_id).where(
        user_roles_table.c.role_id == admin_role.id
    )
    assigned = (await session.execute(stmt)).scalars().first()
    if assigned is not None:
        log.info("admin.bootstrap.not_needed", reason="role_already_assigned")
        return

    stmt = select(UserORM).where(UserORM.username == settings.admin.username)
    existing_admin = (await session.execute(stmt)).scalar_one_or_none()
    if existing_admin is not None:
        log.info("admin.bootstrap.already_exists", username=settings.admin.username)
        return

    session.add(
        UserORM(
            username=settings.admin.username,
            email=None,
            password_hash=settings.admin.password_hash,
            is_active=True,
            roles=[admin_role],
        )
    )
    log.info("admin.bootstrap.created", username=settings.admin.username)


async def _ensure_role(
    session: AsyncSession, name: str, permissions: list[str]
) -> RoleORM:
    stmt = select(RoleORM).where(RoleORM.name == name)
    role = (await session.execute(stmt)).scalar_one_or_none()
    if role is None:
        role = RoleORM(name=name, permissions=permissions)
        session.add(role)
        await session.flush()
        log.info("role.bootstrap.created", role_name=name)
    elif role.permissions != permissions:
        role.permissions = permissions
        session.add(role)
        await session.flush()
        log.info("role.bootstrap.permissions_updated", role_name=name)
    return role


async def _remove_other_roles(session: AsyncSession) -> None:
    """The application only has the admin and the sales roles.

    The accounts that had another role move to the sales role, so no user loses
    the access to the application.
    """
    stmt = select(RoleORM).where(
        RoleORM.name.notin_([ADMIN_ROLE_NAME, SALES_ROLE_NAME])
    )
    roles = (await session.execute(stmt)).scalars().all()
    if not roles:
        return

    sales_role = await _ensure_role(session, SALES_ROLE_NAME, SALES_ROLE_PERMISSIONS)
    for role in roles:
        assigned = (
            await session.execute(
                select(user_roles_table.c.user_id).where(
                    user_roles_table.c.role_id == role.id
                )
            )
        ).scalars()
        for user_id in assigned:
            await session.execute(
                insert(user_roles_table)
                .values(user_id=user_id, role_id=sales_role.id)
                .on_conflict_do_nothing(index_elements=["user_id", "role_id"])
            )
        await session.execute(
            delete(user_roles_table).where(user_roles_table.c.role_id == role.id)
        )
        await session.delete(role)
        log.info("role.bootstrap.removed", role_name=role.name)
