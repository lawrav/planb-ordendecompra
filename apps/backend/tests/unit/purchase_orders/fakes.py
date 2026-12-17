"""Repository fakes for the purchase-order service tests (no real I/O)."""

from dataclasses import replace
from datetime import UTC, datetime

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


def build_end_user(end_user_id: int = 1) -> EndUser:
    return EndUser(
        id=end_user_id,
        tax_id="GUGV720701FB8",
        full_name="VICTOR MANUEL GUERRERO GONZALEZ",
        contract_number="26009",
        person_type=PersonType.PERSONA_FISICA,
    )


def build_supplier(supplier_id: int = 1) -> Supplier:
    return Supplier(
        id=supplier_id,
        legal_name="MABER MOTORS SAPI DE CV",
        tax_id="MMO1808067L7",
        address=Address(
            street="Avenida 5 de Febrero",
            street_number="9940",
            neighborhood="Jurica",
            postal_code="76100",
            city="Querétaro",
            state="Querétaro",
            country="México",
        ),
        phone="442 522 8797",
        email="ventas@maberqro.com",
        contract_number="26009",
        advisor=Advisor(
            id=1,
            name="Jossymar López Cakoulides",
            email="J.lopez2@jlr.maberqro.com",
        ),
        executive=CompanyExecutive(id=1, name="Alejandra Cerda", email=None),
    )


def build_billing_entity(entity_id: int = 1) -> BillingEntity:
    return BillingEntity(
        id=entity_id,
        legal_name="Plan B Administración de Activos S.A. de C.V.",
        tax_id="PMV170428N74",
        tax_regime=TaxRegime(
            id=1,
            code="601",
            name="General de Ley Personas Morales",
        ),
        address=Address(
            street="Av. Moctezuma 3515 Planta baja",
            interior="Hotel Presidente Local 4E",
            neighborhood="Col. Cd. del Sol",
            postal_code="45050",
            city="Zapopan",
            state="Jalisco",
            country="México",
        ),
        email="hola@planbarrendadora.com",
    )


class FakeCatalogRepository:
    """Starting catalog with the values from the specification."""

    def __init__(self) -> None:
        self._end_users = {1: build_end_user()}
        self._suppliers = {1: build_supplier()}
        self._billing_entities = {1: build_billing_entity()}
        self._advisors = {
            1: Advisor(
                id=1,
                name="Jossymar López Cakoulides",
                email="J.lopez2@jlr.maberqro.com",
            )
        }
        self._executives = {
            1: CompanyExecutive(id=1, name="Alejandra Cerda", email=None)
        }
        self._payment_methods = {
            1: PaymentMethod(id=1, code="PPD", name="Pago en parcialidades o diferido")
        }
        self._payment_terms = {1: PaymentTerm(id=1, code="99", name="Por definir")}
        self._cfdi_usages = {
            1: CfdiUsage(id=1, code="I03", name="Equipo de transporte.")
        }
        self._asset_types = {1: AssetType(id=1, code="auto", name="Auto")}
        self._tax_regimes = {
            1: TaxRegime(
                id=1, code="601", name="General de Ley Personas Morales"
            )
        }
        self._next_advisor_id = 2
        self._next_supplier_id = 2
        self._next_billing_entity_id = 2

    async def list_suppliers(self, query: str | None) -> list[Supplier]:
        return list(self._suppliers.values())

    async def list_end_users(self, query: str | None) -> list[EndUser]:
        return list(self._end_users.values())

    async def list_billing_entities(self, query: str | None) -> list[BillingEntity]:
        return list(self._billing_entities.values())

    async def list_advisors(self, query: str | None) -> list[Advisor]:
        return list(self._advisors.values())

    async def list_company_executives(
        self, query: str | None
    ) -> list[CompanyExecutive]:
        return list(self._executives.values())

    async def list_payment_methods(self) -> list[PaymentMethod]:
        return list(self._payment_methods.values())

    async def list_payment_terms(self) -> list[PaymentTerm]:
        return list(self._payment_terms.values())

    async def list_cfdi_usages(self) -> list[CfdiUsage]:
        return list(self._cfdi_usages.values())

    async def list_tax_regimes(self) -> list[TaxRegime]:
        return []

    async def list_asset_types(self) -> list[AssetType]:
        return list(self._asset_types.values())

    def add_advisor(self, advisor: Advisor) -> None:
        self._advisors[advisor.id or 0] = advisor

    async def upsert_end_user(self, end_user: EndUserCreate) -> EndUser:
        """Registers the end user by tax id: it is created or updated."""
        existing = self._end_users.get(1)
        registered = EndUser(
            id=existing.id if existing else None,
            tax_id=end_user.tax_id,
            full_name=end_user.full_name,
            contract_number=existing.contract_number if existing else None,
            person_type=end_user.person_type,
        )
        self._end_users[registered.id or 1] = registered
        return registered

    async def get_supplier(self, supplier_id: int) -> Supplier | None:
        return self._suppliers.get(supplier_id)

    async def get_end_user(self, end_user_id: int) -> EndUser | None:
        return self._end_users.get(end_user_id)

    async def get_billing_entity(self, billing_entity_id: int) -> BillingEntity | None:
        return self._billing_entities.get(billing_entity_id)

    async def get_advisor(self, advisor_id: int) -> Advisor | None:
        return self._advisors.get(advisor_id)

    async def get_company_executive(self, executive_id: int) -> CompanyExecutive | None:
        return self._executives.get(executive_id)

    async def get_payment_method(self, payment_method_id: int) -> PaymentMethod | None:
        return self._payment_methods.get(payment_method_id)

    async def get_payment_term(self, payment_term_id: int) -> PaymentTerm | None:
        return self._payment_terms.get(payment_term_id)

    async def get_cfdi_usage(self, cfdi_usage_id: int) -> CfdiUsage | None:
        return self._cfdi_usages.get(cfdi_usage_id)

    async def get_asset_type(self, asset_type_id: int) -> AssetType | None:
        return self._asset_types.get(asset_type_id)

    async def get_tax_regime(self, tax_regime_id: int) -> TaxRegime | None:
        return self._tax_regimes.get(tax_regime_id)

    async def get_supplier_by_tax_id(self, tax_id: str) -> Supplier | None:
        for supplier in self._suppliers.values():
            if supplier.tax_id == tax_id:
                return supplier
        return None

    async def get_billing_entity_by_tax_id(self, tax_id: str) -> BillingEntity | None:
        for entity in self._billing_entities.values():
            if entity.tax_id == tax_id:
                return entity
        return None

    async def find_advisor_by_name(self, name: str) -> Advisor | None:
        needle = name.strip().lower()
        for advisor in self._advisors.values():
            if advisor.name.strip().lower() == needle:
                return advisor
        return None

    async def create_advisor(self, name: str) -> Advisor:
        advisor = Advisor(id=self._next_advisor_id, name=name, email=None)
        self._advisors[advisor.id or 0] = advisor
        self._next_advisor_id += 1
        return advisor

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
        supplier = Supplier(
            id=self._next_supplier_id,
            legal_name=legal_name,
            tax_id=tax_id,
            address=address,
            phone=phone,
            email=email,
            contract_number=None,
            advisor=self._advisors.get(advisor_id),
            executive=None,
        )
        self._suppliers[supplier.id or 0] = supplier
        self._next_supplier_id += 1
        return supplier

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
        current = self._suppliers[supplier_id]
        updated = replace(
            current,
            legal_name=legal_name,
            tax_id=tax_id,
            address=address,
            phone=phone,
            email=email,
            advisor=self._advisors.get(advisor_id),
        )
        self._suppliers[supplier_id] = updated
        return updated

    async def create_billing_entity(
        self,
        *,
        legal_name: str,
        tax_id: str,
        tax_regime_id: int,
        address: Address,
        email: str,
    ) -> BillingEntity:
        entity = BillingEntity(
            id=self._next_billing_entity_id,
            legal_name=legal_name,
            tax_id=tax_id,
            tax_regime=self._tax_regimes[tax_regime_id],
            address=address,
            email=email,
        )
        self._billing_entities[entity.id or 0] = entity
        self._next_billing_entity_id += 1
        return entity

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
        current = self._billing_entities[billing_entity_id]
        updated = replace(
            current,
            legal_name=legal_name,
            tax_id=tax_id,
            tax_regime=self._tax_regimes[tax_regime_id],
            address=address,
            email=email,
        )
        self._billing_entities[billing_entity_id] = updated
        return updated


class FakePurchaseOrderRepository:
    def __init__(self) -> None:
        self._orders: dict[int, PurchaseOrder] = {}
        self._next_id = 1
        self._next_order_number = 1

    async def next_order_number(self) -> str:
        number = f"{self._next_order_number:04d}"
        self._next_order_number += 1
        return number

    async def create(self, order: PurchaseOrder) -> PurchaseOrder:
        now = datetime.now(UTC)
        items = [
            PurchaseOrderItem(
                id=index + 1,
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
            for index, item in enumerate(order.items)
        ]
        stored = PurchaseOrder(
            id=self._next_id,
            order_number=order.order_number,
            contract_number=order.contract_number,
            issued_on=order.issued_on,
            scheduled_payment_date=order.scheduled_payment_date,
            status=order.status,
            end_user=order.end_user,
            supplier=order.supplier,
            billing_entity=order.billing_entity,
            asset_type=order.asset_type,
            payment_method=order.payment_method,
            payment_term=order.payment_term,
            cfdi_usage=order.cfdi_usage,
            items=items,
            subtotal=order.subtotal,
            discount=order.discount,
            total=order.total,
            requested_by_user_id=order.requested_by_user_id,
            requested_by_name=order.requested_by_name,
            created_at=now,
            updated_at=now,
        )
        self._orders[stored.id] = stored
        self._next_id += 1
        return stored

    async def update(self, order: PurchaseOrder) -> PurchaseOrder:
        stored = replace(order, id=order.id, updated_at=datetime.now(UTC))
        self._orders[order.id or 0] = stored
        return stored

    async def delete(self, purchase_order_id: int) -> None:
        self._orders.pop(purchase_order_id, None)

    async def get_by_id(self, purchase_order_id: int) -> PurchaseOrder | None:
        return self._orders.get(purchase_order_id)

    async def list_orders(
        self,
        *,
        query: str | None,
        status: PurchaseOrderStatus | None,
        pagination: PaginationParams,
    ) -> PagedResult[PurchaseOrder]:
        orders = sorted(self._orders.values(), key=lambda order: order.id)
        if query:
            orders = [
                order
                for order in orders
                if query.lower() in order.order_number.lower()
                or query.lower() in order.end_user.full_name.lower()
            ]
        if status is not None:
            orders = [order for order in orders if order.status == status]
        start = pagination.offset
        page_items = orders[start : start + pagination.size]
        return PagedResult(
            items=page_items,
            total_items=len(orders),
            page=pagination.page,
            size=pagination.size,
        )
