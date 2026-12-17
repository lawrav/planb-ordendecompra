"""seed the accounts of the team and keep only the two companies that invoice

The accounts of the people who use the application are seeded with their full
name, their email and their role. The catalog of company executives is seeded
with the same people, so the capture of the purchase order offers them. The
companies that can be invoiced are reduced to Plan B Administracion de Activos
and Plan Multiasistencia: the ones that were only examples are removed, and
with them the orders that pointed at them.

Revision ID: c3d4e5f6a7b8
Revises: b2c3d4e5f6a7
Create Date: 2026-12-17 00:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c3d4e5f6a7b8"
down_revision: str | Sequence[str] | None = "b2c3d4e5f6a7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Contraseña inicial de las cuentas; cada persona la cambia desde su perfil.
INITIAL_PASSWORD_HASH = "$2b$12$9WR.5Yg5L0qLVEqgPu2dDeM8cBuBNsoacpsCFoglfu13Aw1/y0m3i"

ADMIN_ROLE = "admin"
SALES_ROLE = "ventas"

PEOPLE = (
    ("Javier", "Javier Velázquez", "planbarrendadora@gmail.com", ADMIN_ROLE),
    ("Moni", "Monica Ledesma", "promo@planbarrendadora.com", SALES_ROLE),
    ("Paloma", "Paloma Castro", "control@planbarrendadora.com", SALES_ROLE),
    ("Rebeca", "Rebeca Anaya", "rebeca@planbarrendadora.com", SALES_ROLE),
    ("Janet", "Janet Pérez", "janet@planbarrendadora.com", SALES_ROLE),
)

BILLING_ENTITY_TAX_IDS = ("PBA050830IKA", "PMV170428N74")


def upgrade() -> None:
    """Upgrade schema."""
    _seed_accounts()
    _seed_company_executives()
    _keep_only_the_companies_that_invoice()


def downgrade() -> None:
    """Downgrade schema."""
    for username, _full_name, _email, _role in PEOPLE:
        _execute(
            sa.text(
                "DELETE FROM user_roles WHERE user_id = (SELECT id FROM users WHERE username = :username)"
            ),
            username=username,
        )
        _execute(
            sa.text("DELETE FROM users WHERE username = :username"),
            username=username,
        )
    for _username, _full_name, email, _role in PEOPLE:
        _execute(
            sa.text("DELETE FROM company_executives WHERE email = :email"),
            email=email,
        )


def _execute(statement: sa.TextClause, **params: object) -> None:
    """Runs a statement with its parameters."""
    op.get_bind().execute(statement, params)


def _seed_accounts() -> None:
    """Writes the accounts of the people who use the application."""
    usernames = [username for username, _f, _e, _r in PEOPLE]
    # The accounts that are not part of the team leave the database; their
    # email and their role assignment go with them.
    _execute(
        sa.text(
            "DELETE FROM user_roles WHERE user_id IN (SELECT id FROM users WHERE username NOT IN :usernames)"
        ).bindparams(sa.bindparam("usernames", expanding=True)),
        usernames=usernames,
    )
    _execute(
        sa.text("DELETE FROM users WHERE username NOT IN :usernames").bindparams(
            sa.bindparam("usernames", expanding=True)
        ),
        usernames=usernames,
    )

    for username, full_name, email, role in PEOPLE:
        _execute(
            sa.text(
                """
                INSERT INTO users (username, full_name, email, password_hash, is_active, created_at, updated_at)
                VALUES (:username, :full_name, :email, :password_hash, true, now(), now())
                ON CONFLICT (username) DO UPDATE SET
                    full_name = EXCLUDED.full_name,
                    email = EXCLUDED.email,
                    password_hash = EXCLUDED.password_hash,
                    is_active = true,
                    updated_at = now()
                """
            ),
            username=username,
            full_name=full_name,
            email=email,
            password_hash=INITIAL_PASSWORD_HASH,
        )
        _execute(
            sa.text(
                """
                INSERT INTO user_roles (user_id, role_id)
                SELECT u.id, r.id FROM users u, roles r
                WHERE u.username = :username AND r.name = :role
                ON CONFLICT DO NOTHING
                """
            ),
            username=username,
            role=role,
        )


def _seed_company_executives() -> None:
    """Writes the people of the company in the catalog of executives."""
    for _username, full_name, email, _role in PEOPLE:
        _execute(
            sa.text(
                "UPDATE company_executives SET name = :name, updated_at = now() WHERE email = :email"
            ),
            name=full_name,
            email=email,
        )
        _execute(
            sa.text(
                """
                INSERT INTO company_executives (name, email, created_at, updated_at)
                SELECT CAST(:name AS varchar), CAST(:email AS varchar), now(), now()
                WHERE NOT EXISTS (
                    SELECT 1 FROM company_executives WHERE email = CAST(:email AS varchar)
                )
                """
            ),
            name=full_name,
            email=email,
        )


def _keep_only_the_companies_that_invoice() -> None:
    """Removes the companies that were only examples."""
    tax_ids = list(BILLING_ENTITY_TAX_IDS)
    # The orders that pointed at them are example orders too: they go first,
    # because the orders keep a reference to the company that invoices.
    _execute(
        sa.text(
            """
            DELETE FROM purchase_order_items
            WHERE purchase_order_id IN (
                SELECT id FROM purchase_orders
                WHERE billing_entity_id IN (
                    SELECT id FROM billing_entities WHERE tax_id NOT IN :tax_ids
                )
            )
            """
        ).bindparams(sa.bindparam("tax_ids", expanding=True)),
        tax_ids=tax_ids,
    )
    _execute(
        sa.text(
            """
            DELETE FROM purchase_orders
            WHERE billing_entity_id IN (
                SELECT id FROM billing_entities WHERE tax_id NOT IN :tax_ids
            )
            """
        ).bindparams(sa.bindparam("tax_ids", expanding=True)),
        tax_ids=tax_ids,
    )
    _execute(
        sa.text("DELETE FROM billing_entities WHERE tax_id NOT IN :tax_ids").bindparams(
            sa.bindparam("tax_ids", expanding=True)
        ),
        tax_ids=tax_ids,
    )
