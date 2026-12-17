import dataclasses
from datetime import UTC, date, datetime
from decimal import Decimal
from io import BytesIO

from pypdf import PdfReader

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
    INSTRUCTION_TEXT,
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
        order_number="0001",
        contract_number="26009",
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
        total=Decimal("5300000.00"),
        requested_by_user_id=7,
        requested_by_name="Javier Velazquez",
        created_at=now,
        updated_at=now,
    )


def _text_of(document: bytes) -> str:
    reader = PdfReader(BytesIO(document))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def test_money_formats_thousands_and_two_decimals() -> None:
    assert _money(Decimal("5300000.00")) == "$5,300,000.00"
    assert _money(Decimal(0)) == "$0.00"


def test_renderer_produces_a_single_page_pdf() -> None:
    document = OrderPdfRenderer().render(
        _order(),
        TEMPLATE,
        logo=None,
        product_image=None,
    )

    assert document.startswith(b"%PDF-")
    assert document.rstrip().endswith(b"%%EOF")
    assert document.count(b"/Type /Page\n") + document.count(b"/Type /Page/") >= 1
    assert len(document) > 2000


def test_document_keeps_one_page_with_long_values() -> None:
    order = _order()
    long_address = "Avenida 5 de Febrero 9940, Piso 3, Despacho 12, Colonia Centro"
    order = dataclasses.replace(
        order,
        supplier=dataclasses.replace(
            order.supplier,
            address=dataclasses.replace(
                order.supplier.address,
                street=long_address,
                street_number=None,
                interior=None,
                neighborhood=None,
                postal_code=None,
                city=None,
                state=None,
                country=None,
            ),
        ),
    )
    order = dataclasses.replace(
        order,
        items=[
            dataclasses.replace(
                order.items[0],
                version="110 L663 4.4 V8 P8S AWD 5DR SWB OCTA " * 4,
                equipment="Equipo completo " * 40,
            )
        ],
    )

    document = OrderPdfRenderer().render(
        order,
        TEMPLATE,
        logo=None,
        product_image=None,
    )

    reader = PdfReader(BytesIO(document))
    assert len(reader.pages) == 1


def test_fixed_texts_are_the_ones_from_the_specification() -> None:
    assert CONFIRMATION_TEXT.startswith("Agradeceremos suministrar la unidad")
    assert INSTRUCTION_TEXT.startswith("Favor de no entregar la unidad")


def test_document_follows_the_layout_of_the_reference() -> None:
    text = _text_of(
        OrderPdfRenderer().render(
            _order(),
            TEMPLATE,
            logo=None,
            product_image=None,
        )
    )

    for label in (
        "Orden de Compra",
        "Contrato:",
        "No. Orden:",
        "Fecha:",
        "Proveedor:",
        "Facturar a:",
        "Empresa:",
        "RFC:",
        "Dirección:",
        "Asesor:",
        "Correo:",
        "Ejecutivo:",
        "Régimen fiscal:",
        "Usuario Final:",
        "Detalles del Equipo:",
        "Marca:",
        "Modelo:",
        "Año:",
        "Color:",
        "Versión:",
        "No. Serie:",
        "Equipo:",
        "Cant.",
        "Precio Unit",
        "Total",
        "Fecha de Pago:",
        "Método de pago:",
        "Uso de CFDI:",
        "Forma de Pago:",
        "Subtotal:",
        "Descuento:",
        "Importante:",
        "Solicitado por:",
        "Aprobado por:",
        "Firma de Autorización:",
        "Director:",
    ):
        assert label in text, label

    assert "IVA" not in text
    assert "Impreso:" not in text
    assert "$5,300,000.00" in text
    assert "26009" in text
    assert "(PF)" in text
