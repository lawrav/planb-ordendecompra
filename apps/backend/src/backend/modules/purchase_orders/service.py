from dataclasses import dataclass, replace
from datetime import UTC, date, datetime
from decimal import ROUND_HALF_UP, Decimal

from backend.core.logging import log
from backend.core.models import PagedResult, PaginationParams
from backend.modules.purchase_orders.domain.commands import (
    PurchaseOrderCreate,
    PurchaseOrderData,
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
    AssetType,
    BillingEntity,
    CfdiUsage,
    CompanyExecutive,
    EndUser,
    PaymentMethod,
    PaymentTerm,
    PurchaseOrder,
    PurchaseOrderItem,
    PurchaseOrderStatus,
    Supplier,
    TaxRegime,
)
from backend.modules.purchase_orders.repository import (
    CatalogRepository,
    PurchaseOrderRepository,
)

CENT = Decimal("0.01")
MAX_MODEL_YEAR_AGE = 10


@dataclass(frozen=True, slots=True)
class _ResolvedOrder:
    """The catalogs and the amounts of an order, ready to be persisted."""

    end_user: EndUser
    supplier: Supplier
    billing_entity: BillingEntity
    asset_type: AssetType
    payment_method: PaymentMethod
    payment_term: PaymentTerm
    cfdi_usage: CfdiUsage
    item: PurchaseOrderItem
    subtotal: Decimal
    discount: Decimal
    total: Decimal


class PurchaseOrderService:
    def __init__(
        self,
        repository: PurchaseOrderRepository,
        catalog_repository: CatalogRepository,
    ) -> None:
        self._repository = repository
        self._catalog_repository = catalog_repository

    async def create(self, command: PurchaseOrderCreate) -> PurchaseOrder:
        log.info(
            "purchase_order.create.start",
            end_user_tax_id=command.data.end_user.tax_id,
            supplier_id=command.data.supplier_id,
        )
        resolved = await self._resolve(command.data)
        order_number = await self._repository.next_order_number()

        order = PurchaseOrder(
            id=None,
            order_number=order_number,
            contract_number=command.data.contract_number,
            issued_on=command.data.issued_on or date.today(),
            scheduled_payment_date=command.data.scheduled_payment_date,
            status=PurchaseOrderStatus.DRAFT,
            end_user=resolved.end_user,
            supplier=resolved.supplier,
            billing_entity=resolved.billing_entity,
            asset_type=resolved.asset_type,
            payment_method=resolved.payment_method,
            payment_term=resolved.payment_term,
            cfdi_usage=resolved.cfdi_usage,
            items=[resolved.item],
            subtotal=resolved.subtotal,
            discount=resolved.discount,
            total=resolved.total,
            requested_by_user_id=command.requested_by_user_id,
            requested_by_name=command.requested_by_name,
            created_at=datetime.now(UTC),  # replaced by the database clock on insert
            updated_at=datetime.now(UTC),
        )
        created = await self._repository.create(order)
        log.info(
            "purchase_order.created",
            purchase_order_id=created.id,
            order_number=created.order_number,
            total=str(created.total),
        )
        return created

    async def update(self, command: PurchaseOrderUpdate) -> PurchaseOrder:
        log.info(
            "purchase_order.update.start",
            purchase_order_id=command.purchase_order_id,
            status=command.status.value,
        )
        current = await self._repository.get_by_id(command.purchase_order_id)
        if current is None:
            raise PurchaseOrderNotFoundError(command.purchase_order_id)

        resolved = await self._resolve(command.data)
        updated = await self._repository.update(
            replace(
                current,
                contract_number=command.data.contract_number,
                issued_on=command.data.issued_on or current.issued_on,
                scheduled_payment_date=command.data.scheduled_payment_date,
                status=command.status,
                end_user=resolved.end_user,
                supplier=resolved.supplier,
                billing_entity=resolved.billing_entity,
                asset_type=resolved.asset_type,
                payment_method=resolved.payment_method,
                payment_term=resolved.payment_term,
                cfdi_usage=resolved.cfdi_usage,
                items=[resolved.item],
                subtotal=resolved.subtotal,
                discount=resolved.discount,
                total=resolved.total,
            )
        )
        log.info(
            "purchase_order.updated",
            purchase_order_id=updated.id,
            status=updated.status.value,
        )
        return updated

    async def delete(self, purchase_order_id: int) -> None:
        log.info("purchase_order.delete.start", purchase_order_id=purchase_order_id)
        current = await self._repository.get_by_id(purchase_order_id)
        if current is None:
            raise PurchaseOrderNotFoundError(purchase_order_id)
        await self._repository.delete(purchase_order_id)
        log.info("purchase_order.deleted", purchase_order_id=purchase_order_id)

    async def get(
        self, purchase_order_id: int, *, can_find: bool, user_id: int
    ) -> PurchaseOrder:
        log.info("purchase_order.get.start", purchase_order_id=purchase_order_id)
        order = await self._repository.get_by_id(purchase_order_id)
        if order is None:
            raise PurchaseOrderNotFoundError(purchase_order_id)
        if not can_find and order.requested_by_user_id != user_id:
            log.warning(
                "purchase_order.get.access_denied",
                purchase_order_id=purchase_order_id,
                user_id=user_id,
            )
            raise PurchaseOrderAccessDeniedError()
        log.info("purchase_order.get.end", purchase_order_id=purchase_order_id)
        return order

    async def list_orders(
        self,
        *,
        query: str | None,
        status: PurchaseOrderStatus | None,
        pagination: PaginationParams,
    ) -> PagedResult[PurchaseOrder]:
        log.info(
            "purchase_order.list_orders.start",
            query=query,
            status=status.value if status else None,
            page=pagination.page,
            size=pagination.size,
        )
        result = await self._repository.list_orders(
            query=query, status=status, pagination=pagination
        )
        log.info(
            "purchase_order.list_orders.end",
            total_items=result.total_items,
            returned=len(result.items),
        )
        return result

    async def list_suppliers(self, query: str | None) -> list[Supplier]:
        return await self._catalog_repository.list_suppliers(query)

    async def list_end_users(self, query: str | None) -> list[EndUser]:
        return await self._catalog_repository.list_end_users(query)

    async def list_billing_entities(self, query: str | None) -> list[BillingEntity]:
        return await self._catalog_repository.list_billing_entities(query)

    async def list_advisors(self, query: str | None) -> list[Advisor]:
        return await self._catalog_repository.list_advisors(query)

    async def list_company_executives(
        self, query: str | None
    ) -> list[CompanyExecutive]:
        return await self._catalog_repository.list_company_executives(query)

    async def list_payment_methods(self) -> list[PaymentMethod]:
        return await self._catalog_repository.list_payment_methods()

    async def list_payment_terms(self) -> list[PaymentTerm]:
        return await self._catalog_repository.list_payment_terms()

    async def list_cfdi_usages(self) -> list[CfdiUsage]:
        return await self._catalog_repository.list_cfdi_usages()

    async def list_tax_regimes(self) -> list[TaxRegime]:
        return await self._catalog_repository.list_tax_regimes()

    async def list_asset_types(self) -> list[AssetType]:
        return await self._catalog_repository.list_asset_types()

    async def _resolve(self, data: PurchaseOrderData) -> _ResolvedOrder:
        """Resolves the catalogs of the order and calculates its amounts."""
        self._validate_model_year(data.item.model_year)

        end_user = await self._catalog_repository.upsert_end_user(data.end_user)
        supplier = await self._require_supplier(data.supplier_id)
        billing_entity = await self._require_billing_entity(data.billing_entity_id)
        asset_type = await self._require_asset_type(data.asset_type_id)
        payment_method = await self._require_payment_method(data.payment_method_id)
        payment_term = await self._require_payment_term(data.payment_term_id)
        cfdi_usage = await self._require_cfdi_usage(data.cfdi_usage_id)
        advisor = await self._resolve_advisor(data.advisor_id, supplier)
        executive = await self._resolve_executive(data.executive_id, supplier)

        supplier = self._with_contacts(supplier, advisor, executive)

        line_total = self._money(data.item.quantity * data.item.unit_price)
        subtotal = self._money(line_total)
        discount = self._money(data.discount)
        total = self._money(subtotal - discount)
        if total < 0:
            log.warning("purchase_order.discount_exceeds_subtotal")
            raise DiscountExceedsSubtotalError()

        item = PurchaseOrderItem(
            id=None,
            brand=data.item.brand,
            model=data.item.model,
            version=data.item.version,
            model_year=data.item.model_year,
            color=data.item.color,
            serial_number=data.item.serial_number,
            equipment=data.item.equipment,
            image_url=data.item.image_url,
            quantity=data.item.quantity,
            unit_price=data.item.unit_price,
            line_total=line_total,
        )
        return _ResolvedOrder(
            end_user=end_user,
            supplier=supplier,
            billing_entity=billing_entity,
            asset_type=asset_type,
            payment_method=payment_method,
            payment_term=payment_term,
            cfdi_usage=cfdi_usage,
            item=item,
            subtotal=subtotal,
            discount=discount,
            total=total,
        )

    @staticmethod
    def _money(value: Decimal) -> Decimal:
        return value.quantize(CENT, rounding=ROUND_HALF_UP)

    @staticmethod
    def _validate_model_year(model_year: int) -> None:
        minimum_year = date.today().year - MAX_MODEL_YEAR_AGE
        if model_year < minimum_year:
            raise InvalidModelYearError(model_year, minimum_year)

    @staticmethod
    def _with_contacts(
        supplier: Supplier,
        advisor: Advisor | None,
        executive: CompanyExecutive | None,
    ) -> Supplier:
        return Supplier(
            id=supplier.id,
            legal_name=supplier.legal_name,
            tax_id=supplier.tax_id,
            address=supplier.address,
            phone=supplier.phone,
            email=supplier.email,
            contract_number=supplier.contract_number,
            advisor=advisor,
            executive=executive,
        )

    async def _resolve_advisor(
        self, advisor_id: int | None, supplier: Supplier
    ) -> Advisor | None:
        if advisor_id is None:
            return supplier.advisor
        advisor = await self._catalog_repository.get_advisor(advisor_id)
        if advisor is None:
            raise CatalogEntryNotFoundError("advisor", advisor_id)
        return advisor

    async def _resolve_executive(
        self, executive_id: int | None, supplier: Supplier
    ) -> CompanyExecutive | None:
        if executive_id is None:
            return supplier.executive
        executive = await self._catalog_repository.get_company_executive(executive_id)
        if executive is None:
            raise CatalogEntryNotFoundError("company_executive", executive_id)
        return executive

    async def _require_supplier(self, supplier_id: int) -> Supplier:
        supplier = await self._catalog_repository.get_supplier(supplier_id)
        if supplier is None:
            raise CatalogEntryNotFoundError("supplier", supplier_id)
        return supplier

    async def _require_billing_entity(self, billing_entity_id: int) -> BillingEntity:
        entity = await self._catalog_repository.get_billing_entity(billing_entity_id)
        if entity is None:
            raise CatalogEntryNotFoundError("billing_entity", billing_entity_id)
        return entity

    async def _require_asset_type(self, asset_type_id: int) -> AssetType:
        asset_type = await self._catalog_repository.get_asset_type(asset_type_id)
        if asset_type is None:
            raise CatalogEntryNotFoundError("asset_type", asset_type_id)
        return asset_type

    async def _require_payment_method(self, payment_method_id: int) -> PaymentMethod:
        method = await self._catalog_repository.get_payment_method(payment_method_id)
        if method is None:
            raise CatalogEntryNotFoundError("payment_method", payment_method_id)
        return method

    async def _require_payment_term(self, payment_term_id: int) -> PaymentTerm:
        term = await self._catalog_repository.get_payment_term(payment_term_id)
        if term is None:
            raise CatalogEntryNotFoundError("payment_term", payment_term_id)
        return term

    async def _require_cfdi_usage(self, cfdi_usage_id: int) -> CfdiUsage:
        usage = await self._catalog_repository.get_cfdi_usage(cfdi_usage_id)
        if usage is None:
            raise CatalogEntryNotFoundError("cfdi_usage", cfdi_usage_id)
        return usage
