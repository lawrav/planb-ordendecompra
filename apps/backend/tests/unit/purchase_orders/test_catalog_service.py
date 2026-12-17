import pytest

from backend.modules.purchase_orders.catalog_service import CatalogService
from backend.modules.purchase_orders.domain.commands import (
    BillingEntityCreate,
    BillingEntityUpdate,
    SupplierCreate,
    SupplierUpdate,
)
from backend.modules.purchase_orders.domain.exceptions import (
    CatalogEntryAlreadyExistsError,
    CatalogEntryNotFoundError,
)
from backend.modules.purchase_orders.domain.models import Address
from tests.unit.purchase_orders.fakes import FakeCatalogRepository

ADDRESS = Address(
    street="Avenida 5 de Febrero",
    street_number="9940",
    neighborhood="Jurica",
    postal_code="76100",
    city="Querétaro",
    state="Querétaro",
    country="México",
)


def _supplier_command(**overrides: object) -> SupplierCreate:
    values: dict[str, object] = {
        "legal_name": "NUEVA MOTORS SAPI DE CV",
        "tax_id": "NMO180806ABC",
        "address": ADDRESS,
        "phone": "442 522 8797",
        "email": "ventas@nuemotors.com",
        "advisor_name": "Ana Torres",
    }
    values.update(overrides)
    return SupplierCreate(**values)  # type: ignore[arg-type]


def _billing_entity_command(**overrides: object) -> BillingEntityCreate:
    values: dict[str, object] = {
        "legal_name": "Plan B Servicios S.A. de C.V.",
        "tax_id": "PBS170428XYZ",
        "tax_regime_id": 1,
        "address": ADDRESS,
        "email": "facturacion@planbarrendadora.com",
    }
    values.update(overrides)
    return BillingEntityCreate(**values)  # type: ignore[arg-type]


async def test_create_supplier_registers_the_supplier_in_the_catalog() -> None:
    repository = FakeCatalogRepository()
    service = CatalogService(repository)

    supplier = await service.create_supplier(_supplier_command())

    assert supplier.legal_name == "NUEVA MOTORS SAPI DE CV"
    assert supplier.tax_id == "NMO180806ABC"
    assert supplier.email == "ventas@nuemotors.com"
    assert supplier.address.city == "Querétaro"
    assert supplier.advisor is not None
    assert supplier.advisor.name == "Ana Torres"


async def test_create_supplier_reuses_the_advisor_with_the_same_name() -> None:
    repository = FakeCatalogRepository()
    service = CatalogService(repository)

    supplier = await service.create_supplier(
        _supplier_command(advisor_name="  jossymar lópez cakoulides  ")
    )

    assert supplier.advisor is not None
    assert supplier.advisor.id == 1
    assert len(repository._advisors) == 1


async def test_create_supplier_rejects_a_repeated_tax_id() -> None:
    repository = FakeCatalogRepository()
    service = CatalogService(repository)

    with pytest.raises(CatalogEntryAlreadyExistsError):
        await service.create_supplier(_supplier_command(tax_id="MMO1808067L7"))


async def test_update_supplier_keeps_its_own_tax_id() -> None:
    repository = FakeCatalogRepository()
    service = CatalogService(repository)

    supplier = await service.update_supplier(
        SupplierUpdate(
            supplier_id=1,
            legal_name="MABER MOTORS SAPI DE CV",
            tax_id="MMO1808067L7",
            address=ADDRESS,
            phone="442 522 0000",
            email="nuevo@maberqro.com",
            advisor_name="Jossymar López Cakoulides",
        )
    )

    assert supplier.phone == "442 522 0000"
    assert supplier.email == "nuevo@maberqro.com"


async def test_update_supplier_rejects_the_tax_id_of_another_supplier() -> None:
    repository = FakeCatalogRepository()
    service = CatalogService(repository)
    await service.create_supplier(_supplier_command())

    with pytest.raises(CatalogEntryAlreadyExistsError):
        await service.update_supplier(
            SupplierUpdate(
                supplier_id=1,
                legal_name="MABER MOTORS SAPI DE CV",
                tax_id="NMO180806ABC",
                address=ADDRESS,
                phone=None,
                email=None,
                advisor_name="Jossymar López Cakoulides",
            )
        )


async def test_create_billing_entity_registers_the_company() -> None:
    repository = FakeCatalogRepository()
    service = CatalogService(repository)

    entity = await service.create_billing_entity(_billing_entity_command())

    assert entity.legal_name == "Plan B Servicios S.A. de C.V."
    assert entity.email == "facturacion@planbarrendadora.com"
    assert entity.tax_regime.code == "601"


async def test_create_billing_entity_rejects_a_repeated_tax_id() -> None:
    repository = FakeCatalogRepository()
    service = CatalogService(repository)

    with pytest.raises(CatalogEntryAlreadyExistsError):
        await service.create_billing_entity(
            _billing_entity_command(tax_id="PMV170428N74")
        )


async def test_create_billing_entity_requires_an_existing_tax_regime() -> None:
    repository = FakeCatalogRepository()
    service = CatalogService(repository)

    with pytest.raises(CatalogEntryNotFoundError):
        await service.create_billing_entity(_billing_entity_command(tax_regime_id=99))


async def test_update_billing_entity_changes_the_company() -> None:
    repository = FakeCatalogRepository()
    service = CatalogService(repository)

    entity = await service.update_billing_entity(
        BillingEntityUpdate(
            billing_entity_id=1,
            legal_name="Plan B Administración de Activos S.A. de C.V.",
            tax_id="PMV170428N74",
            tax_regime_id=1,
            address=ADDRESS,
            email="nuevo@planbarrendadora.com",
        )
    )

    assert entity.email == "nuevo@planbarrendadora.com"
