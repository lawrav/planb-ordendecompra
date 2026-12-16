"""start the registry of purchase orders again and update the billing entities

The purchase orders of the previous registry are removed and the consecutive
order number starts again at 0001. The companies that can be invoiced keep
their current data: Plan B Administracion de Activos and Plan Multiasistencia.

Revision ID: a1b2c3d4e5f6
Revises: f7a8b9c0d1e2
Create Date: 2026-12-16 00:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a1b2c3d4e5f6"
down_revision: str | Sequence[str] | None = "f7a8b9c0d1e2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

PLAN_B_NAME = "Plan B Administracion de Activos SA de CV"
PLAN_B_TAX_ID = "PBA050830IKA"
PLAN_MULTIASISTENCIA_NAME = "Plan Multiasistencia SA de CV"
PLAN_MULTIASISTENCIA_TAX_ID = "PMV170428N74"

PLAN_B_ADDRESS = {
    "street": "AV. MOCTEZUMA # 3515",
    "interior": "INTERIOR LOCAL E 1,2,7 Y 8",
    "neighborhood": "COLONIA CIUDAD DEL SOL",
    "postal_code": "45050",
    "city": "ZAPOPAN",
    "state": "JALISCO",
    "country": "México",
    "email": "facturas@planbarrendadora.com",
}

PLAN_MULTIASISTENCIA_ADDRESS = {
    "street": "AV MOCTEZUMA #3515",
    "interior": "INTERIOR LOCAL G9",
    "neighborhood": "COLONIA CIUDAD DEL SOL",
    "postal_code": "45050",
    "city": "ZAPOPAN",
    "state": "JALISCO",
    "country": "México",
    "email": "facturas@planmultiasistencia.com",
}


def upgrade() -> None:
    """Upgrade schema."""
    _reset_purchase_orders()
    _update_billing_entities()


def _reset_purchase_orders() -> None:
    """Removes the orders of the previous registry and restarts the folio."""
    op.execute(sa.text("DELETE FROM purchase_order_items"))
    op.execute(sa.text("DELETE FROM purchase_orders"))
    op.execute(sa.text("ALTER SEQUENCE purchase_order_number_seq RESTART WITH 1"))


def _update_billing_entities() -> None:
    """Writes the data of the two companies that can be invoiced."""
    # Plan B cambia de RFC: con ello queda libre PMV170428N74.
    op.execute(
        sa.text(
            """
            UPDATE billing_entities
            SET legal_name = :name,
                tax_id = :tax_id,
                street = :street,
                interior = :interior,
                neighborhood = :neighborhood,
                postal_code = :postal_code,
                city = :city,
                state = :state,
                country = :country,
                email = :email
            WHERE id = (
                SELECT id FROM billing_entities
                WHERE legal_name LIKE 'Plan B%' OR tax_id = :tax_id
                ORDER BY (legal_name LIKE 'Plan B%') DESC
                LIMIT 1
            )
            """
        ).bindparams(
            name=PLAN_B_NAME,
            tax_id=PLAN_B_TAX_ID,
            **PLAN_B_ADDRESS,
        )
    )

    # Plan Multiasistencia toma PMV170428N74: se actualiza si ya existe.
    op.execute(
        sa.text(
            """
            UPDATE billing_entities
            SET legal_name = :name,
                tax_id = :tax_id,
                street = :street,
                interior = :interior,
                neighborhood = :neighborhood,
                postal_code = :postal_code,
                city = :city,
                state = :state,
                country = :country,
                email = :email
            WHERE tax_id = :tax_id
            """
        ).bindparams(
            name=PLAN_MULTIASISTENCIA_NAME,
            tax_id=PLAN_MULTIASISTENCIA_TAX_ID,
            **PLAN_MULTIASISTENCIA_ADDRESS,
        )
    )

    # Si no existía, se da de alta con el régimen fiscal de las personas morales.
    op.execute(
        sa.text(
            """
            INSERT INTO billing_entities (
                legal_name, tax_id, tax_regime_id, street, interior, neighborhood,
                postal_code, city, state, country, email, created_at, updated_at
            )
            SELECT :name, :tax_id, (SELECT id FROM tax_regimes WHERE code = '601'),
                   :street, :interior, :neighborhood, :postal_code, :city, :state,
                   :country, :email, now(), now()
            WHERE NOT EXISTS (
                SELECT 1 FROM billing_entities WHERE tax_id = :tax_id
            )
            """
        ).bindparams(
            name=PLAN_MULTIASISTENCIA_NAME,
            tax_id=PLAN_MULTIASISTENCIA_TAX_ID,
            **PLAN_MULTIASISTENCIA_ADDRESS,
        )
    )


def downgrade() -> None:
    """Downgrade schema."""
    # Plan Multiasistencia desaparece y Plan B recupera sus datos anteriores.
    op.execute(
        sa.text("DELETE FROM billing_entities WHERE tax_id = :tax_id").bindparams(
            tax_id=PLAN_MULTIASISTENCIA_TAX_ID
        )
    )
    op.execute(
        sa.text(
            """
            UPDATE billing_entities
            SET legal_name = 'Plan B Administración de Activos S.A. de C.V.',
                tax_id = 'PMV170428N74',
                street = 'Av. Moctezuma 3515 Planta baja',
                interior = 'Hotel Presidente Local 4E',
                neighborhood = 'Col. Cd. del Sol',
                postal_code = '45050',
                city = 'Zapopan',
                state = 'Jalisco',
                country = 'México',
                email = 'hola@planbarrendadora.com'
            WHERE legal_name = :name
            """
        ).bindparams(name=PLAN_B_NAME)
    )
