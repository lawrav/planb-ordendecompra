"""Administration of the catalogs that the administrator captures from the app."""

from backend.core.logging import log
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
from backend.modules.purchase_orders.domain.models import (
    Advisor,
    BillingEntity,
    Supplier,
)
from backend.modules.purchase_orders.repository import CatalogRepository

SUPPLIERS_CATALOG = "proveedores"
BILLING_ENTITIES_CATALOG = "empresas"


class CatalogService:
    """Creates and edits the suppliers and the companies that invoice."""

    def __init__(self, catalog_repository: CatalogRepository) -> None:
        self._catalog_repository = catalog_repository

    async def create_supplier(self, command: SupplierCreate) -> Supplier:
        log.info(
            "catalog.create_supplier.start",
            tax_id=command.tax_id,
            legal_name=command.legal_name,
        )
        await self._ensure_supplier_tax_id_is_free(command.tax_id)
        advisor = await self._resolve_advisor(command.advisor_name)
        supplier = await self._catalog_repository.create_supplier(
            legal_name=command.legal_name,
            tax_id=command.tax_id,
            address=command.address,
            phone=command.phone,
            email=command.email,
            advisor_id=advisor.id or 0,
        )
        log.info("catalog.create_supplier.end", supplier_id=supplier.id)
        return supplier

    async def update_supplier(self, command: SupplierUpdate) -> Supplier:
        log.info("catalog.update_supplier.start", supplier_id=command.supplier_id)
        await self._ensure_supplier_tax_id_is_free(
            command.tax_id, exclude_id=command.supplier_id
        )
        advisor = await self._resolve_advisor(command.advisor_name)
        supplier = await self._catalog_repository.update_supplier(
            command.supplier_id,
            legal_name=command.legal_name,
            tax_id=command.tax_id,
            address=command.address,
            phone=command.phone,
            email=command.email,
            advisor_id=advisor.id or 0,
        )
        log.info("catalog.update_supplier.end", supplier_id=supplier.id)
        return supplier

    async def create_billing_entity(
        self, command: BillingEntityCreate
    ) -> BillingEntity:
        log.info(
            "catalog.create_billing_entity.start",
            tax_id=command.tax_id,
            legal_name=command.legal_name,
        )
        await self._ensure_billing_entity_tax_id_is_free(command.tax_id)
        await self._require_tax_regime(command.tax_regime_id)
        entity = await self._catalog_repository.create_billing_entity(
            legal_name=command.legal_name,
            tax_id=command.tax_id,
            tax_regime_id=command.tax_regime_id,
            address=command.address,
            email=command.email,
        )
        log.info("catalog.create_billing_entity.end", billing_entity_id=entity.id)
        return entity

    async def update_billing_entity(
        self, command: BillingEntityUpdate
    ) -> BillingEntity:
        log.info(
            "catalog.update_billing_entity.start",
            billing_entity_id=command.billing_entity_id,
        )
        await self._ensure_billing_entity_tax_id_is_free(
            command.tax_id, exclude_id=command.billing_entity_id
        )
        await self._require_tax_regime(command.tax_regime_id)
        entity = await self._catalog_repository.update_billing_entity(
            command.billing_entity_id,
            legal_name=command.legal_name,
            tax_id=command.tax_id,
            tax_regime_id=command.tax_regime_id,
            address=command.address,
            email=command.email,
        )
        log.info("catalog.update_billing_entity.end", billing_entity_id=entity.id)
        return entity

    async def _resolve_advisor(self, name: str) -> Advisor:
        """Reuses the advisor with that name, or registers a new one."""
        advisor = await self._catalog_repository.find_advisor_by_name(name)
        if advisor is not None:
            return advisor
        return await self._catalog_repository.create_advisor(name)

    async def _ensure_supplier_tax_id_is_free(
        self, tax_id: str, exclude_id: int | None = None
    ) -> None:
        existing = await self._catalog_repository.get_supplier_by_tax_id(tax_id)
        if existing is not None and existing.id != exclude_id:
            raise CatalogEntryAlreadyExistsError(SUPPLIERS_CATALOG, tax_id)

    async def _ensure_billing_entity_tax_id_is_free(
        self, tax_id: str, exclude_id: int | None = None
    ) -> None:
        existing = await self._catalog_repository.get_billing_entity_by_tax_id(tax_id)
        if existing is not None and existing.id != exclude_id:
            raise CatalogEntryAlreadyExistsError(BILLING_ENTITIES_CATALOG, tax_id)

    async def _require_tax_regime(self, tax_regime_id: int) -> None:
        tax_regime = await self._catalog_repository.get_tax_regime(tax_regime_id)
        if tax_regime is None:
            raise CatalogEntryNotFoundError("tax_regime", tax_regime_id)
