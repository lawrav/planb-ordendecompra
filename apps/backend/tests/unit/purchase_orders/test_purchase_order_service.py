from datetime import date
from decimal import Decimal

import pytest

from backend.core.models import PaginationParams
from backend.modules.purchase_orders.domain.commands import (
    EndUserCreate,
    PurchaseOrderCreate,
    PurchaseOrderData,
    PurchaseOrderItemCreate,
    PurchaseOrderUpdate,
)
from backend.modules.purchase_orders.domain.exceptions import (
    CatalogEntryNotFoundError,
    DiscountExceedsSubtotalError,
    InvalidModelYearError,
    PurchaseOrderAccessDeniedError,
    PurchaseOrderNotFoundError,
)
from backend.modules.purchase_orders.domain.models import (
    Advisor,
    PersonType,
    PurchaseOrderStatus,
)
from backend.modules.purchase_orders.service import PurchaseOrderService
from tests.unit.purchase_orders.fakes import (
    FakeCatalogRepository,
    FakePurchaseOrderRepository,
)


def _data(**overrides: object) -> PurchaseOrderData:
    values: dict[str, object] = {
        "issued_on": date(2026, 9, 11),
        "scheduled_payment_date": date(2026, 9, 17),
        "contract_number": "26009",
        "end_user": EndUserCreate(
            full_name="VICTOR MANUEL GUERRERO GONZALEZ",
            tax_id="GUGV720701FB8",
            person_type=PersonType.PERSONA_FISICA,
        ),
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
    }
    values.update(overrides)
    return PurchaseOrderData(**values)  # type: ignore[arg-type]


def _command(**overrides: object) -> PurchaseOrderCreate:
    return PurchaseOrderCreate(
        data=_data(**overrides),
        requested_by_user_id=7,
        requested_by_name="javier",
    )


def _service() -> PurchaseOrderService:
    return PurchaseOrderService(FakePurchaseOrderRepository(), FakeCatalogRepository())


async def test_create_computes_the_total_after_the_discount() -> None:
    service = _service()

    order = await service.create(_command(discount=Decimal("300000.00")))

    assert order.subtotal == Decimal("5300000.00")
    assert order.discount == Decimal("300000.00")
    assert order.total == Decimal("5000000.00")


async def test_create_does_not_add_the_vat() -> None:
    service = _service()

    order = await service.create(_command())

    assert order.total == Decimal("5300000.00")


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
    await service.create(_command())
    await service.create(_command())

    result = await service.list_orders(
        query="0001", status=None, pagination=PaginationParams(page=1, size=20)
    )

    assert result.total_items == 1
    assert result.items[0].order_number == "0001"


async def test_order_number_is_assigned_consecutively() -> None:
    service = _service()
    first = await service.create(_command())
    second = await service.create(_command())

    assert first.order_number == "0001"
    assert second.order_number == "0002"


async def test_create_starts_as_draft() -> None:
    service = _service()

    order = await service.create(_command())

    assert order.status == PurchaseOrderStatus.DRAFT


async def test_create_keeps_the_contract_number() -> None:
    service = _service()

    order = await service.create(_command(contract_number="26009"))

    assert order.contract_number == "26009"


async def test_create_registers_the_end_user_by_tax_id() -> None:
    service = _service()

    order = await service.create(
        _command(
            end_user=EndUserCreate(
                full_name="ACME S.A. DE C.V.",
                tax_id="ABC010101XXX",
                person_type=PersonType.PERSONA_MORAL,
            )
        )
    )

    assert order.end_user.tax_id == "ABC010101XXX"
    assert order.end_user.full_name == "ACME S.A. DE C.V."
    assert order.end_user.person_type == PersonType.PERSONA_MORAL


async def test_update_changes_the_status_and_the_contract_number() -> None:
    service = _service()
    created = await service.create(_command())

    updated = await service.update(
        PurchaseOrderUpdate(
            purchase_order_id=created.id or 0,
            status=PurchaseOrderStatus.AUTHORIZED,
            data=_data(contract_number="26010"),
        )
    )

    assert updated.status == PurchaseOrderStatus.AUTHORIZED
    assert updated.contract_number == "26010"


async def test_update_keeps_the_order_number() -> None:
    service = _service()
    created = await service.create(_command())

    updated = await service.update(
        PurchaseOrderUpdate(
            purchase_order_id=created.id or 0,
            status=PurchaseOrderStatus.SENT,
            data=_data(),
        )
    )

    assert updated.order_number == created.order_number


async def test_delete_removes_the_order() -> None:
    service = _service()
    created = await service.create(_command())

    await service.delete(created.id or 0)

    with pytest.raises(PurchaseOrderNotFoundError):
        await service.get(created.id or 0, can_find=True, user_id=7)


async def test_delete_raises_not_found_for_unknown_order() -> None:
    service = _service()

    with pytest.raises(PurchaseOrderNotFoundError):
        await service.delete(404)
