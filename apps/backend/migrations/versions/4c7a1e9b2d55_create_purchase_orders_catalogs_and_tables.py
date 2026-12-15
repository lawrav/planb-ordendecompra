"""create purchase order catalogs and purchase orders tables

Revision ID: 4c7a1e9b2d55
Revises: 9b4a2f7c1e3d
Create Date: 2026-12-14 00:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "4c7a1e9b2d55"
down_revision: str | Sequence[str] | None = "9b4a2f7c1e3d"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Official SAT fiscal catalogs, extracted from the catCFDI file published by
# the SAT (CFDI 4.0). They are seeded because on version 1 the catalogs are
# administered directly in the database.
PAYMENT_TERMS = (
    ("01", "Efectivo"),
    ("02", "Cheque nominativo"),
    ("03", "Transferencia electrónica de fondos"),
    ("04", "Tarjeta de crédito"),
    ("05", "Monedero electrónico"),
    ("06", "Dinero electrónico"),
    ("08", "Vales de despensa"),
    ("12", "Dación en pago"),
    ("13", "Pago por subrogación"),
    ("14", "Pago por consignación"),
    ("15", "Condonación"),
    ("17", "Compensación"),
    ("23", "Novación"),
    ("24", "Confusión"),
    ("25", "Remisión de deuda"),
    ("26", "Prescripción o caducidad"),
    ("27", "A satisfacción del acreedor"),
    ("28", "Tarjeta de débito"),
    ("29", "Tarjeta de servicios"),
    ("30", "Aplicación de anticipos"),
    ("31", "Intermediario pagos"),
    ("99", "Por definir"),
)

PAYMENT_METHODS = (
    ("PUE", "Pago en una sola exhibición"),
    ("PPD", "Pago en parcialidades o diferido"),
)

TAX_REGIMES = (
    ("601", "General de Ley Personas Morales"),
    ("603", "Personas Morales con Fines no Lucrativos"),
    ("605", "Sueldos y Salarios e Ingresos Asimilados a Salarios"),
    ("606", "Arrendamiento"),
    ("607", "Régimen de Enajenación o Adquisición de Bienes"),
    ("608", "Demás ingresos"),
    ("610", "Residentes en el Extranjero sin Establecimiento Permanente en México"),
    ("611", "Ingresos por Dividendos (socios y accionistas)"),
    ("612", "Personas Físicas con Actividades Empresariales y Profesionales"),
    ("614", "Ingresos por intereses"),
    ("615", "Régimen de los ingresos por obtención de premios"),
    ("616", "Sin obligaciones fiscales"),
    ("620", "Sociedades Cooperativas de Producción que optan por diferir sus ingresos"),
    ("621", "Incorporación Fiscal"),
    ("622", "Actividades Agrícolas, Ganaderas, Silvícolas y Pesqueras"),
    ("623", "Opcional para Grupos de Sociedades"),
    ("624", "Coordinados"),
    (
        "625",
        "Régimen de las Actividades Empresariales con ingresos a través de Plataformas Tecnológicas",
    ),
    ("626", "Régimen Simplificado de Confianza"),
)

CFDI_USAGES = (
    ("G01", "Adquisición de mercancías."),
    ("G02", "Devoluciones, descuentos o bonificaciones."),
    ("G03", "Gastos en general."),
    ("I01", "Construcciones."),
    ("I02", "Mobiliario y equipo de oficina por inversiones."),
    ("I03", "Equipo de transporte."),
    ("I04", "Equipo de computo y accesorios."),
    ("I05", "Dados, troqueles, moldes, matrices y herramental."),
    ("I06", "Comunicaciones telefónicas."),
    ("I07", "Comunicaciones satelitales."),
    ("I08", "Otra maquinaria y equipo."),
    ("D01", "Honorarios médicos, dentales y gastos hospitalarios."),
    ("D02", "Gastos médicos por incapacidad o discapacidad."),
    ("D03", "Gastos funerales."),
    ("D04", "Donativos."),
    (
        "D05",
        "Intereses reales efectivamente pagados por créditos hipotecarios (casa habitación).",
    ),
    ("D06", "Aportaciones voluntarias al SAR."),
    ("D07", "Primas por seguros de gastos médicos."),
    ("D08", "Gastos de transportación escolar obligatoria."),
    (
        "D09",
        "Depósitos en cuentas para el ahorro, primas que tengan como base planes de pensiones.",
    ),
    ("D10", "Pagos por servicios educativos (colegiaturas)."),
    ("S01", "Sin efectos fiscales."),
    ("CP01", "Pagos"),
    ("CN01", "Nómina"),
)

ASSET_TYPES = (("auto", "Auto"),)


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "advisors",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_advisors_name"), "advisors", ["name"], unique=False)

    op.create_table(
        "company_executives",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_company_executives_name"), "company_executives", ["name"], unique=False
    )

    op.create_table(
        "tax_regimes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=10), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("uq_tax_regimes_code", "tax_regimes", ["code"], unique=True)

    op.create_table(
        "payment_methods",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=10), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("uq_payment_methods_code", "payment_methods", ["code"], unique=True)

    op.create_table(
        "payment_terms",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=10), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("uq_payment_terms_code", "payment_terms", ["code"], unique=True)

    op.create_table(
        "cfdi_usages",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=10), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("uq_cfdi_usages_code", "cfdi_usages", ["code"], unique=True)

    op.create_table(
        "asset_types",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=50), nullable=False),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("uq_asset_types_code", "asset_types", ["code"], unique=True)

    op.create_table(
        "end_users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("tax_id", sa.String(length=13), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("contract_number", sa.String(length=50), nullable=True),
        sa.Column("person_type", sa.String(length=2), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("uq_end_users_tax_id", "end_users", ["tax_id"], unique=True)
    op.create_index(op.f("ix_end_users_tax_id"), "end_users", ["tax_id"], unique=False)
    op.create_index(
        op.f("ix_end_users_full_name"), "end_users", ["full_name"], unique=False
    )

    op.create_table(
        "suppliers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("legal_name", sa.String(length=255), nullable=False),
        sa.Column("tax_id", sa.String(length=13), nullable=False),
        sa.Column("street", sa.String(length=255), nullable=True),
        sa.Column("street_number", sa.String(length=50), nullable=True),
        sa.Column("interior", sa.String(length=100), nullable=True),
        sa.Column("neighborhood", sa.String(length=255), nullable=True),
        sa.Column("postal_code", sa.String(length=20), nullable=True),
        sa.Column("city", sa.String(length=120), nullable=True),
        sa.Column("state", sa.String(length=120), nullable=True),
        sa.Column("country", sa.String(length=120), nullable=True),
        sa.Column("phone", sa.String(length=50), nullable=True),
        sa.Column("contract_number", sa.String(length=50), nullable=True),
        sa.Column("advisor_id", sa.Integer(), nullable=True),
        sa.Column("executive_id", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["advisor_id"], ["advisors.id"]),
        sa.ForeignKeyConstraint(["executive_id"], ["company_executives.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("uq_suppliers_tax_id", "suppliers", ["tax_id"], unique=True)
    op.create_index(
        op.f("ix_suppliers_legal_name"), "suppliers", ["legal_name"], unique=False
    )

    op.create_table(
        "billing_entities",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("legal_name", sa.String(length=255), nullable=False),
        sa.Column("tax_id", sa.String(length=13), nullable=False),
        sa.Column("tax_regime_id", sa.Integer(), nullable=False),
        sa.Column("street", sa.String(length=255), nullable=True),
        sa.Column("street_number", sa.String(length=50), nullable=True),
        sa.Column("interior", sa.String(length=100), nullable=True),
        sa.Column("neighborhood", sa.String(length=255), nullable=True),
        sa.Column("postal_code", sa.String(length=20), nullable=True),
        sa.Column("city", sa.String(length=120), nullable=True),
        sa.Column("state", sa.String(length=120), nullable=True),
        sa.Column("country", sa.String(length=120), nullable=True),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["tax_regime_id"], ["tax_regimes.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "uq_billing_entities_tax_id", "billing_entities", ["tax_id"], unique=True
    )
    op.create_index(
        op.f("ix_billing_entities_legal_name"),
        "billing_entities",
        ["legal_name"],
        unique=False,
    )

    op.create_table(
        "purchase_orders",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("order_number", sa.String(length=50), nullable=False),
        sa.Column("issued_on", sa.Date(), nullable=False),
        sa.Column("scheduled_payment_date", sa.Date(), nullable=False),
        sa.Column(
            "status",
            sa.String(length=20),
            server_default=sa.text("'draft'"),
            nullable=False,
        ),
        sa.Column("end_user_id", sa.Integer(), nullable=False),
        sa.Column("supplier_id", sa.Integer(), nullable=False),
        sa.Column("billing_entity_id", sa.Integer(), nullable=False),
        sa.Column("advisor_id", sa.Integer(), nullable=True),
        sa.Column("executive_id", sa.Integer(), nullable=True),
        sa.Column("asset_type_id", sa.Integer(), nullable=False),
        sa.Column("payment_method_id", sa.Integer(), nullable=False),
        sa.Column("payment_term_id", sa.Integer(), nullable=False),
        sa.Column("cfdi_usage_id", sa.Integer(), nullable=False),
        sa.Column("subtotal", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column(
            "discount",
            sa.Numeric(precision=14, scale=2),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column("taxable_amount", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("tax_amount", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("total", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("requested_by_user_id", sa.Integer(), nullable=False),
        sa.Column("requested_by_name", sa.String(length=150), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["advisor_id"], ["advisors.id"]),
        sa.ForeignKeyConstraint(["asset_type_id"], ["asset_types.id"]),
        sa.ForeignKeyConstraint(["billing_entity_id"], ["billing_entities.id"]),
        sa.ForeignKeyConstraint(["cfdi_usage_id"], ["cfdi_usages.id"]),
        sa.ForeignKeyConstraint(["end_user_id"], ["end_users.id"]),
        sa.ForeignKeyConstraint(["executive_id"], ["company_executives.id"]),
        sa.ForeignKeyConstraint(["payment_method_id"], ["payment_methods.id"]),
        sa.ForeignKeyConstraint(["payment_term_id"], ["payment_terms.id"]),
        sa.ForeignKeyConstraint(["requested_by_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["supplier_id"], ["suppliers.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_purchase_orders_order_number"),
        "purchase_orders",
        ["order_number"],
        unique=False,
    )
    op.create_index(
        op.f("ix_purchase_orders_issued_on"),
        "purchase_orders",
        ["issued_on"],
        unique=False,
    )
    op.create_index(
        op.f("ix_purchase_orders_end_user_id"),
        "purchase_orders",
        ["end_user_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_purchase_orders_status"), "purchase_orders", ["status"], unique=False
    )

    op.create_table(
        "purchase_order_items",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("purchase_order_id", sa.Integer(), nullable=False),
        sa.Column("brand", sa.String(length=120), nullable=False),
        sa.Column("model", sa.String(length=120), nullable=False),
        sa.Column("version", sa.String(length=255), nullable=False),
        sa.Column("model_year", sa.Integer(), nullable=False),
        sa.Column("color", sa.String(length=120), nullable=False),
        sa.Column("serial_number", sa.String(length=120), nullable=False),
        sa.Column("equipment", sa.String(length=500), nullable=False),
        sa.Column("image_url", sa.String(length=1000), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("unit_price", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("line_total", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["purchase_order_id"], ["purchase_orders.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_purchase_order_items_purchase_order_id"),
        "purchase_order_items",
        ["purchase_order_id"],
        unique=False,
    )

    _seed_catalogs()


def _seed_catalogs() -> None:
    """Seeds the official fiscal catalogs and the starting values."""
    payment_terms = sa.table(
        "payment_terms",
        sa.column("code", sa.String),
        sa.column("name", sa.String),
    )
    op.bulk_insert(
        payment_terms,
        [{"code": code, "name": name} for code, name in PAYMENT_TERMS],
    )

    payment_methods = sa.table(
        "payment_methods",
        sa.column("code", sa.String),
        sa.column("name", sa.String),
    )
    op.bulk_insert(
        payment_methods,
        [{"code": code, "name": name} for code, name in PAYMENT_METHODS],
    )

    tax_regimes = sa.table(
        "tax_regimes",
        sa.column("code", sa.String),
        sa.column("name", sa.String),
    )
    op.bulk_insert(
        tax_regimes,
        [{"code": code, "name": name} for code, name in TAX_REGIMES],
    )

    cfdi_usages = sa.table(
        "cfdi_usages",
        sa.column("code", sa.String),
        sa.column("name", sa.String),
    )
    op.bulk_insert(
        cfdi_usages,
        [{"code": code, "name": name} for code, name in CFDI_USAGES],
    )

    asset_types = sa.table(
        "asset_types",
        sa.column("code", sa.String),
        sa.column("name", sa.String),
    )
    op.bulk_insert(
        asset_types,
        [{"code": code, "name": name} for code, name in ASSET_TYPES],
    )

    # Starting values of the business catalogs (PlanB loads them).
    advisors = sa.table(
        "advisors",
        sa.column("name", sa.String),
        sa.column("email", sa.String),
    )
    op.bulk_insert(
        advisors,
        [
            {
                "name": "Jossymar López Cakoulides",
                "email": "J.lopez2@jlr.maberqro.com",
            }
        ],
    )

    executives = sa.table(
        "company_executives",
        sa.column("name", sa.String),
        sa.column("email", sa.String),
    )
    op.bulk_insert(
        executives,
        [{"name": "Alejandra Cerda", "email": "alejandra@planbarrendadora.com"}],
    )

    end_users = sa.table(
        "end_users",
        sa.column("tax_id", sa.String),
        sa.column("full_name", sa.String),
        sa.column("contract_number", sa.String),
        sa.column("person_type", sa.String),
    )
    op.bulk_insert(
        end_users,
        [
            {
                "tax_id": "GUGV720701FB8",
                "full_name": "VICTOR MANUEL GUERRERO GONZALEZ",
                "contract_number": "26009",
                "person_type": "PF",
            }
        ],
    )

    op.execute(
        sa.text(
            """
            INSERT INTO suppliers (
                legal_name, tax_id, street, street_number, neighborhood,
                postal_code, city, state, country, phone, contract_number,
                advisor_id, executive_id
            )
            SELECT 'MABER MOTORS SAPI DE CV', 'MMO1808067L7', 'Avenida 5 de Febrero',
                   '9940', 'Jurica', '76100', 'Querétaro', 'Querétaro', 'México',
                   '442 522 8797', '26009',
                   (SELECT id FROM advisors WHERE name = 'Jossymar López Cakoulides'),
                   (SELECT id FROM company_executives WHERE name = 'Alejandra Cerda')
            """
        )
    )

    op.execute(
        sa.text(
            """
            INSERT INTO billing_entities (
                legal_name, tax_id, tax_regime_id, street, street_number, interior,
                neighborhood, postal_code, city, state, country, email
            )
            SELECT 'Plan B Administración de Activos S.A. de C.V.', 'PMV170428N74',
                   (SELECT id FROM tax_regimes WHERE code = '601'),
                   'Av. Moctezuma 3515 Planta baja', NULL, 'Hotel Presidente Local 4E',
                   'Col. Cd. del Sol', '45050', 'Zapopan', 'Jalisco', 'México',
                   'hola@planbarrendadora.com'
            """
        )
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("purchase_order_items")
    op.drop_index(
        op.f("ix_purchase_order_items_purchase_order_id"),
        table_name="purchase_order_items",
    )
    op.drop_table("purchase_orders")
    op.drop_index(op.f("ix_purchase_orders_status"), table_name="purchase_orders")
    op.drop_index(op.f("ix_purchase_orders_end_user_id"), table_name="purchase_orders")
    op.drop_index(op.f("ix_purchase_orders_issued_on"), table_name="purchase_orders")
    op.drop_index(op.f("ix_purchase_orders_order_number"), table_name="purchase_orders")
    op.drop_table("billing_entities")
    op.drop_index(op.f("ix_billing_entities_legal_name"), table_name="billing_entities")
    op.drop_index("uq_billing_entities_tax_id", table_name="billing_entities")
    op.drop_table("suppliers")
    op.drop_index(op.f("ix_suppliers_legal_name"), table_name="suppliers")
    op.drop_index("uq_suppliers_tax_id", table_name="suppliers")
    op.drop_table("end_users")
    op.drop_index(op.f("ix_end_users_full_name"), table_name="end_users")
    op.drop_index(op.f("ix_end_users_tax_id"), table_name="end_users")
    op.drop_index("uq_end_users_tax_id", table_name="end_users")
    op.drop_table("asset_types")
    op.drop_index("uq_asset_types_code", table_name="asset_types")
    op.drop_table("cfdi_usages")
    op.drop_index("uq_cfdi_usages_code", table_name="cfdi_usages")
    op.drop_table("payment_terms")
    op.drop_index("uq_payment_terms_code", table_name="payment_terms")
    op.drop_table("payment_methods")
    op.drop_index("uq_payment_methods_code", table_name="payment_methods")
    op.drop_table("tax_regimes")
    op.drop_index("uq_tax_regimes_code", table_name="tax_regimes")
    op.drop_table("company_executives")
    op.drop_index(op.f("ix_company_executives_name"), table_name="company_executives")
    op.drop_table("advisors")
    op.drop_index(op.f("ix_advisors_name"), table_name="advisors")
