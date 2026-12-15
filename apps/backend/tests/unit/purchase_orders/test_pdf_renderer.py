from datetime import UTC, date, datetime
from decimal import Decimal

from backend.modules.purchase_orders.domain.models import (
    AssetType,
    CfdiUsage,
    PaymentMethod,
    PaymentTerm,
    PurchaseOrder,
    PurchaseOrderItem,
    PurchaseOrderStatus,
)
from backend.modules.purchase_orders.pdf.renderer import OrderPdfRenderer, _money
from backend.modules.purchase_orders.pdf.template import (
    CONFIRMATION_TEXT,
    NOTE_TEXT,
    DocumentTemplate,
)
from tests.unit.purchase_orders.fakes import (
    build_billing_entity,
    build_end_user,
    build_supplier,
)

TEMPLATE = DocumentTemplate(
    company_name="Plan b) Arrendadora",
    logo_url="",
    address="Av. Moctezuma 3515 Planta baja, Zapopan, Jalisco",
    email="hola@planbarrendadora.com",
)


def _order() -> PurchaseOrder:
    now = datetime.now(UTC)
    return PurchaseOrder(
        id=1,
        order_number="531",
        issued_on=date(2026, 9, 11),
        scheduled_payment_date=date(2026, 9, 17),
        status=PurchaseOrderStatus.DRAFT,
        end_user=build_end_user(),
        supplier=build_supplier(),
        billing_entity=build_billing_entity(),
        asset_type=AssetType(id=1, code="auto", name="Auto"),
        payment_method=PaymentMethod(
            id=1, code="PPD", name="Pago en parcialidades o diferido"
        ),
        payment_term=PaymentTerm(id=1, code="99", name="Por definir"),
        cfdi_usage=CfdiUsage(id=1, code="I03", name="Equipo de transporte."),
        items=[
            PurchaseOrderItem(
                id=1,
                brand="LAND ROVER",
                model="DEFENDER",
                version="110 L663 4.4 V8 P8S AWD 5DR SWB OCTA",
                model_year=2026,
                color="Sargasso Blue",
                serial_number="SALEA7B92T2636850",
                equipment="El propio de la versión",
                image_url="https://example.com/defender.jpg",
                quantity=1,
                unit_price=Decimal("5300000.00"),
                line_total=Decimal("5300000.00"),
            )
        ],
        subtotal=Decimal("5300000.00"),
        discount=Decimal("0.00"),
        taxable_amount=Decimal("5300000.00"),
        tax_amount=Decimal("848000.00"),
        total=Decimal("6148000.00"),
        requested_by_user_id=7,
        requested_by_name="Javier Velazquez",
        created_at=now,
        updated_at=now,
    )


def test_money_formats_thousands_and_two_decimals() -> None:
    assert _money(Decimal("5300000.00")) == "$5,300,000.00"
    assert _money(Decimal(0)) == "$0.00"


def test_renderer_produces_a_single_page_pdf() -> None:
    document = OrderPdfRenderer().render(
        _order(),
        TEMPLATE,
        logo=None,
        product_image=None,
        printed_at=datetime(2026, 9, 11, 13, 18, 37, tzinfo=UTC),
    )

    assert document.startswith(b"%PDF-")
    assert document.rstrip().endswith(b"%%EOF")
    assert document.count(b"/Type /Page\n") + document.count(b"/Type /Page/") >= 1
    assert len(document) > 2000


def test_fixed_texts_are_the_ones_from_the_specification() -> None:
    assert CONFIRMATION_TEXT.startswith("En confirmación a nuestras conversaciones")
    assert NOTE_TEXT.startswith("Favor de no entregar la unidad")
