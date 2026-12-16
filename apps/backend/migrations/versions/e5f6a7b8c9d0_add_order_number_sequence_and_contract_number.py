"""add the consecutive order number sequence, the contract number and the new catalogs

The application now assigns the order number (a consecutive number that starts
at 0001) and the order keeps its own contract number, assigned by the
administrator. The user that requested an order may be deleted, so the orders
keep the name of their requester and the reference becomes optional.

Revision ID: e5f6a7b8c9d0
Revises: b8e5d3c9a701
Create Date: 2026-12-16 00:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e5f6a7b8c9d0"
down_revision: str | Sequence[str] | None = "b8e5d3c9a701"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Asset types added to the seeded catalog.
NEW_ASSET_TYPES = (("maquinaria", "Maquinaria"), ("equipo", "Equipo"))


def upgrade() -> None:
    """Upgrade schema."""
    op.execute(
        sa.text("CREATE SEQUENCE IF NOT EXISTS purchase_order_number_seq START 1")
    )

    op.add_column(
        "purchase_orders",
        sa.Column("contract_number", sa.String(length=50), nullable=True),
    )

    # The requester may be deleted: the orders keep the name of their author.
    op.alter_column(
        "purchase_orders",
        "requested_by_user_id",
        existing_type=sa.Integer(),
        nullable=True,
    )
    op.execute(
        sa.text(
            "ALTER TABLE purchase_orders "
            "DROP CONSTRAINT IF EXISTS purchase_orders_requested_by_user_id_fkey"
        )
    )
    op.create_foreign_key(
        "purchase_orders_requested_by_user_id_fkey",
        "purchase_orders",
        "users",
        ["requested_by_user_id"],
        ["id"],
        ondelete="SET NULL",
    )

    # The person type now distinguishes PM from PFAE.
    op.alter_column(
        "end_users",
        "person_type",
        existing_type=sa.String(length=2),
        type_=sa.String(length=4),
    )

    _seed_asset_types()


def _seed_asset_types() -> None:
    """Adds the asset types that did not exist yet."""
    for code, name in NEW_ASSET_TYPES:
        op.execute(
            sa.text(
                "INSERT INTO asset_types (code, name) "
                "SELECT :code, :name WHERE NOT EXISTS "
                "(SELECT 1 FROM asset_types WHERE code = :code)"
            ).bindparams(code=code, name=name)
        )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute(sa.text("DROP SEQUENCE IF EXISTS purchase_order_number_seq"))

    op.drop_column("purchase_orders", "contract_number")

    op.execute(
        sa.text(
            "ALTER TABLE purchase_orders "
            "DROP CONSTRAINT IF EXISTS purchase_orders_requested_by_user_id_fkey"
        )
    )
    op.create_foreign_key(
        "purchase_orders_requested_by_user_id_fkey",
        "purchase_orders",
        "users",
        ["requested_by_user_id"],
        ["id"],
    )
    op.alter_column(
        "purchase_orders",
        "requested_by_user_id",
        existing_type=sa.Integer(),
        nullable=False,
    )

    op.execute(
        sa.text("UPDATE end_users SET person_type = 'PF' WHERE person_type = 'PFAE'")
    )
    op.alter_column(
        "end_users",
        "person_type",
        existing_type=sa.String(length=4),
        type_=sa.String(length=2),
    )

    op.execute(
        sa.text("DELETE FROM asset_types WHERE code IN ('maquinaria', 'equipo')")
    )
