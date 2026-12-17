from backend.modules.purchase_orders.pdf.assets import load_bundled_logo
from backend.modules.purchase_orders.pdf.renderer import OrderPdfRenderer
from backend.modules.purchase_orders.pdf.template import DocumentTemplate
from tests.unit.purchase_orders.test_pdf_renderer import _order

TEMPLATE = DocumentTemplate(
    company_name="Plan b) Arrendadora",
    logo_url="",
    address="Av. Moctezuma 3515 Planta baja, Zapopan, Jalisco",
    email="hola@planbarrendadora.com",
)


def test_the_bundled_logo_is_readable() -> None:
    logo = load_bundled_logo()

    assert logo is not None
    assert logo.width > 0
    assert logo.height > 0
    assert logo.data.startswith(b"\x89PNG")


def test_the_document_prints_the_bundled_logo() -> None:
    logo = load_bundled_logo()

    document = OrderPdfRenderer().render(
        _order(), TEMPLATE, logo=logo, product_image=None
    )

    assert document.startswith(b"%PDF")
    assert b"/Image" in document
