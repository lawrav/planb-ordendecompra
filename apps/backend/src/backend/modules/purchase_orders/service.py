from datetime import UTC, date, datetime
from decimal import ROUND_HALF_UP, Decimal

from backend.core.logging import log
from backend.core.models import PagedResult, PaginationParams
from backend.modules.purchase_orders.domain.commands import PurchaseOrderCreate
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

# Fixed 16% VAT, applied to the amount after the discount.
TAX_RATE = Decimal("0.16")
CENT = Decimal("0.01")
MAX_MODEL_YEAR_AGE = 10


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
            order_number=command.order_number,
            end_user_id=command.end_user_id,
            supplier_id=command.supplier_id,
        )
        self._validate_model_year(command.item.model_year)

        end_user = await self._require_end_user(command.end_user_id)
        supplier = await self._require_supplier(command.supplier_id)
        billing_entity = await self._require_billing_entity(command.billing_entity_id)
        asset_type = await self._require_asset_type(command.asset_type_id)
        payment_method = await self._require_payment_method(command.payment_method_id)
        payment_term = await self._require_payment_term(command.payment_term_id)
        cfdi_usage = await self._require_cfdi_usage(command.cfdi_usage_id)
        advisor = await self._resolve_advisor(command.advisor_id, supplier)
        executive = await self._resolve_executive(command.executive_id, supplier)

        supplier = self._with_contacts(supplier, advisor, executive)

        line_total = self._money(command.item.quantity * command.item.unit_price)
        subtotal = self._money(line_total)
        discount = self._money(command.discount)
        taxable_amount = self._money(subtotal - discount)
        if taxable_amount < 0:
            log.warning(
                "purchase_order.create.discount_exceeds_subtotal",
                order_number=command.order_number,
            )
            raise DiscountExceedsSubtotalError()
        tax_amount = self._money(taxable_amount * TAX_RATE)
        total = self._money(taxable_amount + tax_amount)

        issued_on = command.issued_on or date.today()
        item = PurchaseOrderItem(
            id=None,
            brand=command.item.brand,
            model=command.item.model,
            version=command.item.version,
            model_year=command.item.model_year,
            color=command.item.color,
            serial_number=command.item.serial_number,
            equipment=command.item.equipment,
            image_url=command.item.image_url,
            quantity=command.item.quantity,
            unit_price=command.item.unit_price,
            line_total=line_total,
        )
        order = PurchaseOrder(
            id=None,
            order_number=command.order_number,
            issued_on=issued_on,
            scheduled_payment_date=command.scheduled_payment_date,
            status=command.status,
            end_user=end_user,
            supplier=supplier,
            billing_entity=billing_entity,
            asset_type=asset_type,
            payment_method=payment_method,
            payment_term=payment_term,
            cfdi_usage=cfdi_usage,
            items=[item],
            subtotal=subtotal,
            discount=discount,
            taxable_amount=taxable_amount,
            tax_amount=tax_amount,
            total=total,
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
            address_lines=supplier.address_lines,
            phone=supplier.phone,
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

    async def _require_end_user(self, end_user_id: int) -> EndUser:
        end_user = await self._catalog_repository.get_end_user(end_user_id)
        if end_user is None:
            raise CatalogEntryNotFoundError("end_user", end_user_id)
        return end_user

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
