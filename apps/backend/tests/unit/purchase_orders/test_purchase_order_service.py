from datetime import date
from decimal import Decimal

import pytest

from backend.core.models import PaginationParams
from backend.modules.purchase_orders.domain.commands import (
    PurchaseOrderCreate,
    PurchaseOrderItemCreate,
)
from backend.modules.purchase_orders.domain.exceptions import (
    CatalogEntryNotFoundError,
    DiscountExceedsSubtotalError,
    InvalidModelYearError,
    PurchaseOrderAccessDeniedError,
    PurchaseOrderNotFoundError,
)
from backend.modules.purchase_orders.domain.models import Advisor, PurchaseOrderStatus
from backend.modules.purchase_orders.service import PurchaseOrderService
from tests.unit.purchase_orders.fakes import (
    FakeCatalogRepository,
    FakePurchaseOrderRepository,
)


def _command(**overrides: object) -> PurchaseOrderCreate:
    values: dict[str, object] = {
        "order_number": "531",
        "issued_on": date(2026, 9, 11),
        "scheduled_payment_date": date(2026, 9, 17),
        "status": PurchaseOrderStatus.DRAFT,
        "end_user_id": 1,
        "supplier_id": 1,
        "billing_entity_id": 1,
        "advisor_id": None,
        "executive_id": None,
        "asset_type_id": 1,
        "payment_method_id": 1,
        "payment_term_id": 1,
        "cfdi_usage_id": 1,
        "discount": Decimal("0.00"),
        "item": PurchaseOrderItemCreate(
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
        ),
        "requested_by_user_id": 7,
        "requested_by_name": "javier",
    }
    values.update(overrides)
    return PurchaseOrderCreate(**values)  # type: ignore[arg-type]


def _service() -> PurchaseOrderService:
    return PurchaseOrderService(FakePurchaseOrderRepository(), FakeCatalogRepository())


async def test_create_computes_totals_with_tax_after_discount() -> None:
    service = _service()

    order = await service.create(_command(discount=Decimal("300000.00")))

    assert order.subtotal == Decimal("5300000.00")
    assert order.discount == Decimal("300000.00")
    assert order.taxable_amount == Decimal("5000000.00")
    assert order.tax_amount == Decimal("800000.00")
    assert order.total == Decimal("5800000.00")


async def test_create_applies_sixteen_percent_tax() -> None:
    service = _service()

    order = await service.create(_command())

    assert order.tax_amount == Decimal("848000.00")
    assert order.total == Decimal("6148000.00")


async def test_create_multiplies_quantity_by_unit_price() -> None:
    service = _service()
    item = PurchaseOrderItemCreate(
        brand="LAND ROVER",
        model="DEFENDER",
        version="110 L663",
        model_year=2026,
        color="Sargasso Blue",
        serial_number="SALEA7B92T2636850",
        equipment="El propio de la versión",
        image_url="https://example.com/defender.jpg",
        quantity=3,
        unit_price=Decimal("1000.50"),
    )

    order = await service.create(_command(item=item))

    assert order.items[0].line_total == Decimal("3001.50")
    assert order.subtotal == Decimal("3001.50")


async def test_create_rejects_model_year_older_than_ten_years() -> None:
    service = _service()
    item = PurchaseOrderItemCreate(
        brand="LAND ROVER",
        model="DEFENDER",
        version="110 L663",
        model_year=2000,
        color="Sargasso Blue",
        serial_number="SALEA7B92T2636850",
        equipment="El propio de la versión",
        image_url="https://example.com/defender.jpg",
        quantity=1,
        unit_price=Decimal("1000.00"),
    )

    with pytest.raises(InvalidModelYearError):
        await service.create(_command(item=item))


async def test_create_rejects_discount_greater_than_subtotal() -> None:
    service = _service()

    with pytest.raises(DiscountExceedsSubtotalError):
        await service.create(_command(discount=Decimal("6000000.00")))


async def test_create_rejects_unknown_catalog_reference() -> None:
    service = _service()

    with pytest.raises(CatalogEntryNotFoundError):
        await service.create(_command(supplier_id=999))


async def test_create_assigns_today_when_issued_on_is_missing() -> None:
    service = _service()

    order = await service.create(_command(issued_on=None))

    assert order.issued_on == date.today()


async def test_create_keeps_the_supplier_advisor_and_executive() -> None:
    service = _service()

    order = await service.create(_command())

    assert order.supplier.advisor is not None
    assert order.supplier.advisor.name == "Jossymar López Cakoulides"
    assert order.supplier.executive is not None
    assert order.supplier.executive.name == "Alejandra Cerda"


async def test_create_allows_overriding_the_advisor() -> None:
    catalog = FakeCatalogRepository()
    catalog.add_advisor(Advisor(id=2, name="Otro asesor", email="otro@example.com"))
    service = PurchaseOrderService(FakePurchaseOrderRepository(), catalog)

    order = await service.create(_command(advisor_id=2))

    assert order.supplier.advisor is not None
    assert order.supplier.advisor.name == "Otro asesor"


async def test_get_allows_the_capturing_user() -> None:
    service = _service()
    created = await service.create(_command())

    found = await service.get(created.id or 0, can_find=False, user_id=7)

    assert found.id == created.id


async def test_get_denies_access_to_other_users_order() -> None:
    service = _service()
    created = await service.create(_command())

    with pytest.raises(PurchaseOrderAccessDeniedError):
        await service.get(created.id or 0, can_find=False, user_id=99)


async def test_get_allows_directors_regardless_of_the_capturing_user() -> None:
    service = _service()
    created = await service.create(_command())

    found = await service.get(created.id or 0, can_find=True, user_id=99)

    assert found.id == created.id


async def test_get_raises_not_found_for_unknown_order() -> None:
    service = _service()

    with pytest.raises(PurchaseOrderNotFoundError):
        await service.get(404, can_find=True, user_id=1)


async def test_list_orders_filters_by_query() -> None:
    service = _service()
    await service.create(_command(order_number="531"))
    await service.create(_command(order_number="900"))

    result = await service.list_orders(
        query="531", status=None, pagination=PaginationParams(page=1, size=20)
    )

    assert result.total_items == 1
    assert result.items[0].order_number == "531"


async def test_order_number_can_be_repeated() -> None:
    service = _service()
    first = await service.create(_command(order_number="531"))
    second = await service.create(_command(order_number="531"))

    assert first.id != second.id
