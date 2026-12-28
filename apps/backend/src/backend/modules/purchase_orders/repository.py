from dataclasses import replace
from decimal import Decimal
from typing import cast

from sqlalchemy import Select, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.core.exceptions import ResourceNotFoundError
from backend.core.logging import log
from backend.core.models import PagedResult, PaginationParams
from backend.modules.purchase_orders.domain.commands import EndUserCreate
from backend.modules.purchase_orders.domain.models import (
    Address,
    Advisor,
    AssetType,
    BillingEntity,
    CfdiUsage,
    CompanyExecutive,
    EndUser,
    PaymentMethod,
    PaymentTerm,
    PersonType,
    PurchaseOrder,
    PurchaseOrderItem,
    PurchaseOrderStatus,
    Supplier,
    TaxRegime,
)
from backend.modules.purchase_orders.orm import (
    AdvisorORM,
    AssetTypeORM,
    BillingEntityORM,
    CfdiUsageORM,
    CompanyExecutiveORM,
    EndUserORM,
    PaymentMethodORM,
    PaymentTermORM,
    PurchaseOrderItemORM,
    PurchaseOrderORM,
    SupplierORM,
    TaxRegimeORM,
)


def _address(
    street: str | None,
    street_number: str | None,
    interior: str | None,
    neighborhood: str | None,
    postal_code: str | None,
    city: str | None,
    state: str | None,
    country: str | None,
) -> Address:
    """Address of a catalog entry, read from its stored parts."""
    return Address(
        street=street,
        street_number=street_number,
        interior=interior,
        neighborhood=neighborhood,
        postal_code=postal_code,
        city=city,
        state=state,
        country=country,
    )


class CatalogRepository:
    """Catalog reads: on version 1 they are only queried, never edited."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_suppliers(self, query: str | None) -> list[Supplier]:
        log.debug("purchase_order.repository.list_suppliers.start", query=query)
        stmt = select(SupplierORM).options(
            selectinload(SupplierORM.advisor), selectinload(SupplierORM.executive)
        )
        if query:
            pattern = f"%{query}%"
            stmt = stmt.where(
                SupplierORM.legal_name.ilike(pattern)
                | SupplierORM.tax_id.ilike(pattern)
                | SupplierORM.contract_number.ilike(pattern)
            )
        stmt = stmt.order_by(SupplierORM.legal_name)
        orms = (await self._session.execute(stmt)).scalars().all()
        suppliers = [self._supplier_to_domain(orm) for orm in orms]
        log.debug(
            "purchase_order.repository.list_suppliers.end", returned=len(suppliers)
        )
        return suppliers

    async def list_end_users(self, query: str | None) -> list[EndUser]:
        log.debug("purchase_order.repository.list_end_users.start", query=query)
        stmt = select(EndUserORM)
        if query:
            pattern = f"%{query}%"
            stmt = stmt.where(
                EndUserORM.full_name.ilike(pattern) | EndUserORM.tax_id.ilike(pattern)
            )
        stmt = stmt.order_by(EndUserORM.full_name)
        orms = (await self._session.execute(stmt)).scalars().all()
        end_users = [self._end_user_to_domain(orm) for orm in orms]
        log.debug(
            "purchase_order.repository.list_end_users.end", returned=len(end_users)
        )
        return end_users

    async def list_billing_entities(self, query: str | None) -> list[BillingEntity]:
        log.debug("purchase_order.repository.list_billing_entities.start", query=query)
        stmt = select(BillingEntityORM).options(
            selectinload(BillingEntityORM.tax_regime)
        )
        if query:
            pattern = f"%{query}%"
            stmt = stmt.where(
                BillingEntityORM.legal_name.ilike(pattern)
                | BillingEntityORM.tax_id.ilike(pattern)
            )
        stmt = stmt.order_by(BillingEntityORM.legal_name)
        orms = (await self._session.execute(stmt)).scalars().all()
        entities = [self._billing_entity_to_domain(orm) for orm in orms]
        log.debug(
            "purchase_order.repository.list_billing_entities.end",
            returned=len(entities),
        )
        return entities

    async def list_advisors(self, query: str | None) -> list[Advisor]:
        log.debug("purchase_order.repository.list_advisors.start", query=query)
        stmt = select(AdvisorORM)
        if query:
            pattern = f"%{query}%"
            stmt = stmt.where(
                AdvisorORM.name.ilike(pattern) | AdvisorORM.email.ilike(pattern)
            )
        stmt = stmt.order_by(AdvisorORM.name)
        orms = (await self._session.execute(stmt)).scalars().all()
        advisors = [Advisor(id=orm.id, name=orm.name, email=orm.email) for orm in orms]
        log.debug("purchase_order.repository.list_advisors.end", returned=len(advisors))
        return advisors

    async def list_company_executives(
        self, query: str | None
    ) -> list[CompanyExecutive]:
        log.debug(
            "purchase_order.repository.list_company_executives.start", query=query
        )
        stmt = select(CompanyExecutiveORM)
        if query:
            pattern = f"%{query}%"
            stmt = stmt.where(
                CompanyExecutiveORM.name.ilike(pattern)
                | CompanyExecutiveORM.email.ilike(pattern)
            )
        stmt = stmt.order_by(CompanyExecutiveORM.name)
        orms = (await self._session.execute(stmt)).scalars().all()
        executives = [
            CompanyExecutive(id=orm.id, name=orm.name, email=orm.email) for orm in orms
        ]
        log.debug(
            "purchase_order.repository.list_company_executives.end",
            returned=len(executives),
        )
        return executives

    async def list_payment_methods(self) -> list[PaymentMethod]:
        stmt = select(PaymentMethodORM).order_by(PaymentMethodORM.code)
        orms = (await self._session.execute(stmt)).scalars().all()
        return [PaymentMethod(id=orm.id, code=orm.code, name=orm.name) for orm in orms]

    async def list_payment_terms(self) -> list[PaymentTerm]:
        stmt = select(PaymentTermORM).order_by(PaymentTermORM.code)
        orms = (await self._session.execute(stmt)).scalars().all()
        return [PaymentTerm(id=orm.id, code=orm.code, name=orm.name) for orm in orms]

    async def list_cfdi_usages(self) -> list[CfdiUsage]:
        stmt = select(CfdiUsageORM).order_by(CfdiUsageORM.code)
        orms = (await self._session.execute(stmt)).scalars().all()
        return [CfdiUsage(id=orm.id, code=orm.code, name=orm.name) for orm in orms]

    async def list_tax_regimes(self) -> list[TaxRegime]:
        stmt = select(TaxRegimeORM).order_by(TaxRegimeORM.code)
        orms = (await self._session.execute(stmt)).scalars().all()
        return [TaxRegime(id=orm.id, code=orm.code, name=orm.name) for orm in orms]

    async def list_asset_types(self) -> list[AssetType]:
        stmt = select(AssetTypeORM).order_by(AssetTypeORM.code)
        orms = (await self._session.execute(stmt)).scalars().all()
        return [AssetType(id=orm.id, code=orm.code, name=orm.name) for orm in orms]

    async def get_supplier(self, supplier_id: int) -> Supplier | None:
        stmt = (
            select(SupplierORM)
            .options(
                selectinload(SupplierORM.advisor),
                selectinload(SupplierORM.executive),
            )
            .where(SupplierORM.id == supplier_id)
        )
        orm = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._supplier_to_domain(orm) if orm is not None else None

    async def get_end_user(self, end_user_id: int) -> EndUser | None:
        orm = await self._session.get(EndUserORM, end_user_id)
        return self._end_user_to_domain(orm) if orm is not None else None

    async def get_billing_entity(self, billing_entity_id: int) -> BillingEntity | None:
        stmt = (
            select(BillingEntityORM)
            .options(selectinload(BillingEntityORM.tax_regime))
            .where(BillingEntityORM.id == billing_entity_id)
        )
        orm = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._billing_entity_to_domain(orm) if orm is not None else None

    async def get_advisor(self, advisor_id: int) -> Advisor | None:
        orm = await self._session.get(AdvisorORM, advisor_id)
        return Advisor(id=orm.id, name=orm.name, email=orm.email) if orm else None

    async def get_company_executive(self, executive_id: int) -> CompanyExecutive | None:
        orm = await self._session.get(CompanyExecutiveORM, executive_id)
        return (
            CompanyExecutive(id=orm.id, name=orm.name, email=orm.email) if orm else None
        )

    async def get_payment_method(self, payment_method_id: int) -> PaymentMethod | None:
        orm = await self._session.get(PaymentMethodORM, payment_method_id)
        return PaymentMethod(id=orm.id, code=orm.code, name=orm.name) if orm else None

    async def get_payment_term(self, payment_term_id: int) -> PaymentTerm | None:
        orm = await self._session.get(PaymentTermORM, payment_term_id)
        return PaymentTerm(id=orm.id, code=orm.code, name=orm.name) if orm else None

    async def get_cfdi_usage(self, cfdi_usage_id: int) -> CfdiUsage | None:
        orm = await self._session.get(CfdiUsageORM, cfdi_usage_id)
        return CfdiUsage(id=orm.id, code=orm.code, name=orm.name) if orm else None

    async def get_tax_regime(self, tax_regime_id: int) -> TaxRegime | None:
        orm = await self._session.get(TaxRegimeORM, tax_regime_id)
        return TaxRegime(id=orm.id, code=orm.code, name=orm.name) if orm else None

    async def get_asset_type(self, asset_type_id: int) -> AssetType | None:
        orm = await self._session.get(AssetTypeORM, asset_type_id)
        return AssetType(id=orm.id, code=orm.code, name=orm.name) if orm else None

    async def upsert_end_user(self, end_user: EndUserCreate) -> EndUser:
        """Registers the end user by tax id: it is created or updated."""
        stmt = select(EndUserORM).where(EndUserORM.tax_id == end_user.tax_id)
        orm = (await self._session.execute(stmt)).scalar_one_or_none()
        if orm is None:
            orm = EndUserORM(
                tax_id=end_user.tax_id,
                full_name=end_user.full_name,
                person_type=end_user.person_type.value,
            )
        else:
            orm.full_name = end_user.full_name
            orm.person_type = end_user.person_type.value
        self._session.add(orm)
        await self._session.flush()
        return self._end_user_to_domain(orm)

    async def get_supplier_by_tax_id(self, tax_id: str) -> Supplier | None:
        stmt = (
            select(SupplierORM)
            .options(
                selectinload(SupplierORM.advisor),
                selectinload(SupplierORM.executive),
            )
            .where(SupplierORM.tax_id == tax_id)
        )
        orm = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._supplier_to_domain(orm) if orm is not None else None

    async def get_billing_entity_by_tax_id(self, tax_id: str) -> BillingEntity | None:
        stmt = (
            select(BillingEntityORM)
            .options(selectinload(BillingEntityORM.tax_regime))
            .where(BillingEntityORM.tax_id == tax_id)
        )
        orm = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._billing_entity_to_domain(orm) if orm is not None else None

    async def find_advisor_by_name(self, name: str) -> Advisor | None:
        """Looks for an advisor by name, ignoring case and surrounding spaces."""
        stmt = select(AdvisorORM).where(
            func.lower(func.trim(AdvisorORM.name)) == name.strip().lower()
        )
        orm = (await self._session.execute(stmt)).scalars().first()
        return Advisor(id=orm.id, name=orm.name, email=orm.email) if orm else None

    async def create_advisor(self, name: str) -> Advisor:
        orm = AdvisorORM(name=name)
        self._session.add(orm)
        await self._session.flush()
        await self._session.commit()
        log.debug("purchase_order.repository.create_advisor", advisor_id=orm.id)
        return Advisor(id=orm.id, name=orm.name, email=orm.email)

    async def create_supplier(
        self,
        *,
        legal_name: str,
        tax_id: str,
        address: Address,
        phone: str | None,
        email: str | None,
        advisor_id: int,
    ) -> Supplier:
        orm = SupplierORM(
            legal_name=legal_name,
            tax_id=tax_id,
            phone=phone,
            email=email,
            advisor_id=advisor_id,
        )
        self._apply_address(orm, address)
        self._session.add(orm)
        await self._session.flush()
        # The relationships are loaded explicitly: reading them lazily outside
        # the async context raises MissingGreenlet.
        await self._session.refresh(orm, ["advisor", "executive"])
        await self._session.commit()
        log.debug("purchase_order.repository.create_supplier", supplier_id=orm.id)
        return self._supplier_to_domain(orm)

    async def update_supplier(
        self,
        supplier_id: int,
        *,
        legal_name: str,
        tax_id: str,
        address: Address,
        phone: str | None,
        email: str | None,
        advisor_id: int,
    ) -> Supplier:
        orm = await self._session.get(SupplierORM, supplier_id)
        if orm is None:
            raise ResourceNotFoundError(
                resource_id=supplier_id, resource_name="supplier"
            )
        orm.legal_name = legal_name
        orm.tax_id = tax_id
        orm.phone = phone
        orm.email = email
        orm.advisor_id = advisor_id
        self._apply_address(orm, address)
        await self._session.flush()
        await self._session.refresh(orm, ["advisor", "executive"])
        await self._session.commit()
        log.debug("purchase_order.repository.update_supplier", supplier_id=orm.id)
        return self._supplier_to_domain(orm)

    async def create_billing_entity(
        self,
        *,
        legal_name: str,
        tax_id: str,
        tax_regime_id: int,
        address: Address,
        email: str,
    ) -> BillingEntity:
        orm = BillingEntityORM(
            legal_name=legal_name,
            tax_id=tax_id,
            tax_regime_id=tax_regime_id,
            email=email,
        )
        self._apply_address(orm, address)
        self._session.add(orm)
        await self._session.flush()
        # The relationship is loaded explicitly: reading it lazily outside the
        # async context raises MissingGreenlet.
        await self._session.refresh(orm, ["tax_regime"])
        await self._session.commit()
        log.debug(
            "purchase_order.repository.create_billing_entity", billing_entity_id=orm.id
        )
        return self._billing_entity_to_domain(orm)

    async def update_billing_entity(
        self,
        billing_entity_id: int,
        *,
        legal_name: str,
        tax_id: str,
        tax_regime_id: int,
        address: Address,
        email: str,
    ) -> BillingEntity:
        orm = await self._session.get(BillingEntityORM, billing_entity_id)
        if orm is None:
            raise ResourceNotFoundError(
                resource_id=billing_entity_id, resource_name="billing_entity"
            )
        orm.legal_name = legal_name
        orm.tax_id = tax_id
        orm.tax_regime_id = tax_regime_id
        orm.email = email
        self._apply_address(orm, address)
        await self._session.flush()
        await self._session.refresh(orm, ["tax_regime"])
        await self._session.commit()
        log.debug(
            "purchase_order.repository.update_billing_entity",
            billing_entity_id=orm.id,
        )
        return self._billing_entity_to_domain(orm)

    @staticmethod
    def _apply_address(orm: SupplierORM | BillingEntityORM, address: Address) -> None:
        orm.street = address.street
        orm.street_number = address.street_number
        orm.interior = address.interior
        orm.neighborhood = address.neighborhood
        orm.postal_code = address.postal_code
        orm.city = address.city
        orm.state = address.state
        orm.country = address.country

    @staticmethod
    def _advisor_to_domain(orm: AdvisorORM | None) -> Advisor | None:
        if orm is None:
            return None
        return Advisor(id=orm.id, name=orm.name, email=orm.email)

    @staticmethod
    def _executive_to_domain(
        orm: CompanyExecutiveORM | None,
    ) -> CompanyExecutive | None:
        if orm is None:
            return None
        return CompanyExecutive(id=orm.id, name=orm.name, email=orm.email)

    @staticmethod
    def _supplier_to_domain(orm: SupplierORM) -> Supplier:
        return Supplier(
            id=orm.id,
            legal_name=orm.legal_name,
            tax_id=orm.tax_id,
            address=_address(
                orm.street,
                orm.street_number,
                orm.interior,
                orm.neighborhood,
                orm.postal_code,
                orm.city,
                orm.state,
                orm.country,
            ),
            phone=orm.phone,
            email=orm.email,
            contract_number=orm.contract_number,
            advisor=CatalogRepository._advisor_to_domain(orm.advisor),
            executive=CatalogRepository._executive_to_domain(orm.executive),
        )

    @staticmethod
    def _end_user_to_domain(orm: EndUserORM) -> EndUser:
        return EndUser(
            id=orm.id,
            tax_id=orm.tax_id,
            full_name=orm.full_name,
            contract_number=orm.contract_number,
            person_type=PersonType(orm.person_type),
        )

    @staticmethod
    def _billing_entity_to_domain(orm: BillingEntityORM) -> BillingEntity:
        return BillingEntity(
            id=orm.id,
            legal_name=orm.legal_name,
            tax_id=orm.tax_id,
            tax_regime=TaxRegime(
                id=orm.tax_regime.id,
                code=orm.tax_regime.code,
                name=orm.tax_regime.name,
            ),
            address=_address(
                orm.street,
                orm.street_number,
                orm.interior,
                orm.neighborhood,
                orm.postal_code,
                orm.city,
                orm.state,
                orm.country,
            ),
            email=orm.email,
        )


class PurchaseOrderRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, order: PurchaseOrder) -> PurchaseOrder:
        log.debug(
            "purchase_order.repository.create.start",
            order_number=order.order_number,
        )
        orm = PurchaseOrderORM(
            order_number=order.order_number,
            contract_number=order.contract_number,
            issued_on=order.issued_on,
            scheduled_payment_date=order.scheduled_payment_date,
            status=order.status.value,
            end_user_id=order.end_user.id,
            supplier_id=order.supplier.id,
            billing_entity_id=order.billing_entity.id,
            advisor_id=order.supplier.advisor.id if order.supplier.advisor else None,
            executive_id=order.supplier.executive.id
            if order.supplier.executive
            else None,
            asset_type_id=order.asset_type.id,
            payment_method_id=order.payment_method.id,
            payment_term_id=order.payment_term.id,
            cfdi_usage_id=order.cfdi_usage.id,
            subtotal=order.subtotal,
            discount=order.discount,
            total=order.total,
            requested_by_user_id=order.requested_by_user_id,
            requested_by_name=order.requested_by_name,
            items=[
                PurchaseOrderItemORM(
                    brand=item.brand,
                    model=item.model,
                    version=item.version,
                    model_year=item.model_year,
                    color=item.color,
                    serial_number=item.serial_number,
                    equipment=item.equipment,
                    image_url=item.image_url,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    line_total=item.line_total,
                )
                for item in order.items
            ],
        )
        self._session.add(orm)
        # flush() assigns the generated identifiers without expiring the object;
        # commit() leaves the session ready for the next request. The order is
        # rebuilt from those identifiers instead of re-reading the relationships,
        # which would load outside an async context.
        await self._session.flush()
        item_ids = [item.id for item in orm.items]
        purchase_order_id = orm.id
        created_at = orm.created_at
        updated_at = orm.updated_at
        await self._session.commit()

        result = replace(
            order,
            id=purchase_order_id,
            items=[
                replace(item, id=item_ids[index] if index < len(item_ids) else None)
                for index, item in enumerate(order.items)
            ],
            created_at=created_at,
            updated_at=updated_at,
        )
        log.debug("purchase_order.repository.create.end", purchase_order_id=result.id)
        return result

    async def next_order_number(self) -> str:
        """Next consecutive order number, starting at 0001."""
        while True:
            value = (
                await self._session.execute(
                    text("SELECT nextval('purchase_order_number_seq')")
                )
            ).scalar_one()
            candidate = f"{int(value):04d}"
            stmt = select(PurchaseOrderORM.id).where(
                PurchaseOrderORM.order_number == candidate
            )
            existing = (await self._session.execute(stmt)).scalar_one_or_none()
            if existing is None:
                return candidate

    async def update(self, order: PurchaseOrder) -> PurchaseOrder:
        log.debug("purchase_order.repository.update", purchase_order_id=order.id)
        orm = await self._session.get(PurchaseOrderORM, order.id)
        if orm is None:
            raise ResourceNotFoundError(
                resource_id=order.id or 0, resource_name="purchase_order"
            )
        item = order.items[0]
        item_orm = orm.items[0] if orm.items else None

        orm.contract_number = order.contract_number
        orm.issued_on = order.issued_on
        orm.scheduled_payment_date = order.scheduled_payment_date
        orm.status = order.status.value
        orm.end_user_id = cast(int, order.end_user.id)
        orm.supplier_id = cast(int, order.supplier.id)
        orm.billing_entity_id = cast(int, order.billing_entity.id)
        orm.advisor_id = (
            cast(int, order.supplier.advisor.id) if order.supplier.advisor else None
        )
        orm.executive_id = (
            cast(int, order.supplier.executive.id) if order.supplier.executive else None
        )
        orm.asset_type_id = cast(int, order.asset_type.id)
        orm.payment_method_id = cast(int, order.payment_method.id)
        orm.payment_term_id = cast(int, order.payment_term.id)
        orm.cfdi_usage_id = cast(int, order.cfdi_usage.id)
        orm.subtotal = order.subtotal
        orm.discount = order.discount
        orm.total = order.total

        if item_orm is None:
            orm.items = [
                PurchaseOrderItemORM(
                    brand=item.brand,
                    model=item.model,
                    version=item.version,
                    model_year=item.model_year,
                    color=item.color,
                    serial_number=item.serial_number,
                    equipment=item.equipment,
                    image_url=item.image_url,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    line_total=item.line_total,
                )
            ]
        else:
            item_orm.brand = item.brand
            item_orm.model = item.model
            item_orm.version = item.version
            item_orm.model_year = item.model_year
            item_orm.color = item.color
            item_orm.serial_number = item.serial_number
            item_orm.equipment = item.equipment
            item_orm.image_url = item.image_url
            item_orm.quantity = item.quantity
            item_orm.unit_price = item.unit_price
            item_orm.line_total = item.line_total

        self._session.add(orm)
        await self._session.commit()
        await self._session.refresh(orm, attribute_names=["updated_at"])
        return replace(order, updated_at=orm.updated_at)

    async def delete(self, purchase_order_id: int) -> None:
        log.debug(
            "purchase_order.repository.delete", purchase_order_id=purchase_order_id
        )
        orm = await self._session.get(PurchaseOrderORM, purchase_order_id)
        if orm is None:
            raise ResourceNotFoundError(
                resource_id=purchase_order_id, resource_name="purchase_order"
            )
        await self._session.delete(orm)
        await self._session.commit()

    @staticmethod
    def _statement() -> Select[PurchaseOrderORM]:
        """Query for the order with every relationship eagerly loaded."""
        return select(PurchaseOrderORM).options(
            selectinload(PurchaseOrderORM.end_user),
            selectinload(PurchaseOrderORM.supplier).selectinload(SupplierORM.advisor),
            selectinload(PurchaseOrderORM.supplier).selectinload(SupplierORM.executive),
            selectinload(PurchaseOrderORM.billing_entity).selectinload(
                BillingEntityORM.tax_regime
            ),
            selectinload(PurchaseOrderORM.advisor),
            selectinload(PurchaseOrderORM.executive),
            selectinload(PurchaseOrderORM.asset_type),
            selectinload(PurchaseOrderORM.payment_method),
            selectinload(PurchaseOrderORM.payment_term),
            selectinload(PurchaseOrderORM.cfdi_usage),
            selectinload(PurchaseOrderORM.items),
        )

    async def get_by_id(self, purchase_order_id: int) -> PurchaseOrder | None:
        stmt = (
            self._statement()
            .where(PurchaseOrderORM.id == purchase_order_id)
            .execution_options(populate_existing=True)
        )
        orm = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._to_domain(orm) if orm is not None else None

    async def list_orders(
        self,
        *,
        query: str | None,
        status: PurchaseOrderStatus | None,
        pagination: PaginationParams,
    ) -> PagedResult[PurchaseOrder]:
        log.debug(
            "purchase_order.repository.list_orders.start",
            query=query,
            status=status.value if status else None,
            page=pagination.page,
            size=pagination.size,
        )
        stmt = self._statement()
        count_stmt = select(func.count()).select_from(PurchaseOrderORM)
        if query:
            pattern = f"%{query}%"
            order_number_filter = PurchaseOrderORM.order_number.ilike(pattern)
            contract_number_filter = PurchaseOrderORM.contract_number.ilike(pattern)
            order_filter = order_number_filter | contract_number_filter
            # The client is matched with a semi-join instead of a correlated
            # subquery: the filter on the clients runs once, not once per order.
            matching_end_users = select(EndUserORM.id).where(
                EndUserORM.full_name.ilike(pattern)
            )
            end_user_filter = PurchaseOrderORM.end_user_id.in_(matching_end_users)
            stmt = stmt.where(order_filter | end_user_filter)
            count_stmt = count_stmt.where(order_filter | end_user_filter)
        if status is not None:
            stmt = stmt.where(PurchaseOrderORM.status == status.value)
            count_stmt = count_stmt.where(PurchaseOrderORM.status == status.value)

        total_items = (await self._session.execute(count_stmt)).scalar_one()
        stmt = (
            stmt.order_by(PurchaseOrderORM.issued_on.desc(), PurchaseOrderORM.id.desc())
            .offset(pagination.offset)
            .limit(pagination.size)
        )
        orms = (await self._session.execute(stmt)).scalars().all()
        result = PagedResult(
            items=[self._to_domain(orm) for orm in orms],
            total_items=total_items,
            page=pagination.page,
            size=pagination.size,
        )
        log.debug(
            "purchase_order.repository.list_orders.end",
            total_items=result.total_items,
            returned=len(result.items),
        )
        return result

    @staticmethod
    def _to_domain(orm: PurchaseOrderORM) -> PurchaseOrder:
        return PurchaseOrder(
            id=orm.id,
            order_number=orm.order_number,
            contract_number=orm.contract_number,
            issued_on=orm.issued_on,
            scheduled_payment_date=orm.scheduled_payment_date,
            status=PurchaseOrderStatus(orm.status),
            end_user=EndUser(
                id=orm.end_user.id,
                tax_id=orm.end_user.tax_id,
                full_name=orm.end_user.full_name,
                contract_number=orm.end_user.contract_number,
                person_type=PersonType(orm.end_user.person_type),
            ),
            supplier=Supplier(
                id=orm.supplier.id,
                legal_name=orm.supplier.legal_name,
                tax_id=orm.supplier.tax_id,
                address=_address(
                    orm.supplier.street,
                    orm.supplier.street_number,
                    orm.supplier.interior,
                    orm.supplier.neighborhood,
                    orm.supplier.postal_code,
                    orm.supplier.city,
                    orm.supplier.state,
                    orm.supplier.country,
                ),
                phone=orm.supplier.phone,
                email=orm.supplier.email,
                contract_number=orm.supplier.contract_number,
                advisor=(
                    Advisor(
                        id=orm.supplier.advisor.id,
                        name=orm.supplier.advisor.name,
                        email=orm.supplier.advisor.email,
                    )
                    if orm.supplier.advisor
                    else None
                ),
                executive=(
                    CompanyExecutive(
                        id=orm.supplier.executive.id,
                        name=orm.supplier.executive.name,
                        email=orm.supplier.executive.email,
                    )
                    if orm.supplier.executive
                    else None
                ),
            ),
            billing_entity=BillingEntity(
                id=orm.billing_entity.id,
                legal_name=orm.billing_entity.legal_name,
                tax_id=orm.billing_entity.tax_id,
                tax_regime=TaxRegime(
                    id=orm.billing_entity.tax_regime.id,
                    code=orm.billing_entity.tax_regime.code,
                    name=orm.billing_entity.tax_regime.name,
                ),
                address=_address(
                    orm.billing_entity.street,
                    orm.billing_entity.street_number,
                    orm.billing_entity.interior,
                    orm.billing_entity.neighborhood,
                    orm.billing_entity.postal_code,
                    orm.billing_entity.city,
                    orm.billing_entity.state,
                    orm.billing_entity.country,
                ),
                email=orm.billing_entity.email,
            ),
            asset_type=AssetType(
                id=orm.asset_type.id,
                code=orm.asset_type.code,
                name=orm.asset_type.name,
            ),
            payment_method=PaymentMethod(
                id=orm.payment_method.id,
                code=orm.payment_method.code,
                name=orm.payment_method.name,
            ),
            payment_term=PaymentTerm(
                id=orm.payment_term.id,
                code=orm.payment_term.code,
                name=orm.payment_term.name,
            ),
            cfdi_usage=CfdiUsage(
                id=orm.cfdi_usage.id,
                code=orm.cfdi_usage.code,
                name=orm.cfdi_usage.name,
            ),
            items=[
                PurchaseOrderItem(
                    id=item.id,
                    brand=item.brand,
                    model=item.model,
                    version=item.version,
                    model_year=item.model_year,
                    color=item.color,
                    serial_number=item.serial_number,
                    equipment=item.equipment,
                    image_url=item.image_url,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    line_total=item.line_total,
                )
                for item in orm.items
            ],
            subtotal=Decimal(orm.subtotal),
            discount=Decimal(orm.discount),
            total=Decimal(orm.total),
            requested_by_user_id=orm.requested_by_user_id,
            requested_by_name=orm.requested_by_name,
            created_at=orm.created_at,
            updated_at=orm.updated_at,
        )
