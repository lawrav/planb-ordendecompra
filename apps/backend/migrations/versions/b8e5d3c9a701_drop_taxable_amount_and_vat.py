"""drop the taxable amount and the vat from the purchase orders

The vehicles already come with the VAT, so the order keeps the subtotal, the
discount and the total (subtotal minus discount) and stops calculating the
16 % VAT.

Revision ID: b8e5d3c9a701
Revises: 4c7a1e9b2d55
Create Date: 2026-12-16 00:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b8e5d3c9a701"
down_revision: str | Sequence[str] | None = "4c7a1e9b2d55"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_column("purchase_orders", "tax_amount")
    op.drop_column("purchase_orders", "taxable_amount")


def downgrade() -> None:
    op.add_column(
        "purchase_orders",
        sa.Column(
            "taxable_amount",
            sa.Numeric(precision=14, scale=2),
            nullable=False,
            server_default="0",
        ),
    )
    op.add_column(
        "purchase_orders",
        sa.Column(
            "tax_amount",
            sa.Numeric(precision=14, scale=2),
            nullable=False,
            server_default="0",
        ),
    )
