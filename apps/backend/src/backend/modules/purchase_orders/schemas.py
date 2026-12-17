from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import AfterValidator, EmailStr, Field, field_validator

from backend.core.models import CoreModel, PagedResult
from backend.modules.purchase_orders.domain.commands import (
    BillingEntityCreate,
    BillingEntityUpdate,
    EndUserCreate,
    PurchaseOrderCreate,
    PurchaseOrderData,
    PurchaseOrderItemCreate,
    PurchaseOrderUpdate,
    SupplierCreate,
    SupplierUpdate,
)
from backend.modules.purchase_orders.domain.models import (
    Address,
    Advisor,
    AssetType,
    BillingEntity,
    CfdiUsage,
    CodedCatalogEntry,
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

CONTRACT_NUMBER_MAX_LENGTH = 50
SEARCH_MAX_LENGTH = 100
MODEL_YEAR_MIN = 1900
MODEL_YEAR_MAX = 2100
MAX_MODEL_YEAR_AGE = 10
LEGAL_NAME_MAX_LENGTH = 255
TAX_ID_MAX_LENGTH = 13
ADVISOR_NAME_MAX_LENGTH = 150
DEFAULT_COUNTRY = "México"

Money = Annotated[
    Decimal,
    Field(max_digits=14, decimal_places=2, ge=0, description="Importe en pesos"),
]


def _validate_image_url(value: str) -> str:
    if not value.startswith(("http://", "https://")):
        raise ValueError("must be an http or https URL")
    return value


def _validate_search(value: str | None) -> str | None:
    if value is None:
        return None
    trimmed = value.strip()
    return trimmed or None


ImageUrl = Annotated[str, Field(max_length=1000), AfterValidator(_validate_image_url)]
Search = Annotated[
    str | None, Field(max_length=SEARCH_MAX_LENGTH), AfterValidator(_validate_search)
]


class AdvisorResponse(CoreModel):
    id: int
    name: str
    email: str | None

    @classmethod
    def from_domain(cls, advisor: Advisor) -> "AdvisorResponse":
        return cls(id=advisor.id or 0, name=advisor.name, email=advisor.email)


class AdvisorListResponse(CoreModel):
    items: list[AdvisorResponse]

    @classmethod
    def from_domain(cls, advisors: list[Advisor]) -> "AdvisorListResponse":
        return cls(items=[AdvisorResponse.from_domain(a) for a in advisors])


class CompanyExecutiveResponse(CoreModel):
    id: int
    name: str
    email: str | None

    @classmethod
    def from_domain(cls, executive: CompanyExecutive) -> "CompanyExecutiveResponse":
        return cls(id=executive.id or 0, name=executive.name, email=executive.email)


class CompanyExecutiveListResponse(CoreModel):
    items: list[CompanyExecutiveResponse]

    @classmethod
    def from_domain(
        cls, executives: list[CompanyExecutive]
    ) -> "CompanyExecutiveListResponse":
        return cls(items=[CompanyExecutiveResponse.from_domain(e) for e in executives])


class CodedCatalogResponse(CoreModel):
    id: int
    code: str
    name: str

    @classmethod
    def from_domain(cls, entry: CodedCatalogEntry) -> "CodedCatalogResponse":
        return cls(id=entry.id or 0, code=entry.code, name=entry.name)


class CodedCatalogListResponse(CoreModel):
    items: list[CodedCatalogResponse]

    @classmethod
    def from_domain(
        cls, entries: list[CodedCatalogEntry]
    ) -> "CodedCatalogListResponse":
        return cls(items=[CodedCatalogResponse.from_domain(e) for e in entries])


class TaxRegimeListResponse(CoreModel):
    items: list[CodedCatalogResponse]

    @classmethod
    def from_domain(cls, regimes: list[TaxRegime]) -> "TaxRegimeListResponse":
        return cls(items=[CodedCatalogResponse.from_domain(r) for r in regimes])


class PaymentMethodListResponse(CoreModel):
    items: list[CodedCatalogResponse]

    @classmethod
    def from_domain(cls, methods: list[PaymentMethod]) -> "PaymentMethodListResponse":
        return cls(items=[CodedCatalogResponse.from_domain(m) for m in methods])


class PaymentTermListResponse(CoreModel):
    items: list[CodedCatalogResponse]

    @classmethod
    def from_domain(cls, terms: list[PaymentTerm]) -> "PaymentTermListResponse":
        return cls(items=[CodedCatalogResponse.from_domain(t) for t in terms])


class CfdiUsageListResponse(CoreModel):
    items: list[CodedCatalogResponse]

    @classmethod
    def from_domain(cls, usages: list[CfdiUsage]) -> "CfdiUsageListResponse":
        return cls(items=[CodedCatalogResponse.from_domain(u) for u in usages])


class AssetTypeListResponse(CoreModel):
    items: list[CodedCatalogResponse]

    @classmethod
    def from_domain(cls, asset_types: list[AssetType]) -> "AssetTypeListResponse":
        return cls(items=[CodedCatalogResponse.from_domain(a) for a in asset_types])


class EndUserResponse(CoreModel):
    id: int
    tax_id: str
    full_name: str
    contract_number: str | None
    person_type: PersonType

    @classmethod
    def from_domain(cls, end_user: EndUser) -> "EndUserResponse":
        return cls(
            id=end_user.id or 0,
            tax_id=end_user.tax_id,
            full_name=end_user.full_name,
            contract_number=end_user.contract_number,
            person_type=end_user.person_type,
        )


class EndUserListResponse(CoreModel):
    items: list[EndUserResponse]

    @classmethod
    def from_domain(cls, end_users: list[EndUser]) -> "EndUserListResponse":
        return cls(items=[EndUserResponse.from_domain(e) for e in end_users])


class AddressResponse(CoreModel):
    """Address of a catalog entry, with the parts in which it is stored."""

    street: str | None
    street_number: str | None
    interior: str | None
    neighborhood: str | None
    postal_code: str | None
    city: str | None
    state: str | None
    country: str | None

    @classmethod
    def from_domain(cls, address: Address) -> "AddressResponse":
        return cls(
            street=address.street,
            street_number=address.street_number,
            interior=address.interior,
            neighborhood=address.neighborhood,
            postal_code=address.postal_code,
            city=address.city,
            state=address.state,
            country=address.country,
        )


class SupplierResponse(CoreModel):
    id: int
    legal_name: str
    tax_id: str
    address: AddressResponse
    phone: str | None
    email: str | None
    contract_number: str | None
    advisor: AdvisorResponse | None
    executive: CompanyExecutiveResponse | None

    @classmethod
    def from_domain(cls, supplier: Supplier) -> "SupplierResponse":
        return cls(
            id=supplier.id or 0,
            legal_name=supplier.legal_name,
            tax_id=supplier.tax_id,
            address=AddressResponse.from_domain(supplier.address),
            phone=supplier.phone,
            email=supplier.email,
            contract_number=supplier.contract_number,
            advisor=(
                AdvisorResponse.from_domain(supplier.advisor)
                if supplier.advisor
                else None
            ),
            executive=(
                CompanyExecutiveResponse.from_domain(supplier.executive)
                if supplier.executive
                else None
            ),
        )


class SupplierListResponse(CoreModel):
    items: list[SupplierResponse]

    @classmethod
    def from_domain(cls, suppliers: list[Supplier]) -> "SupplierListResponse":
        return cls(items=[SupplierResponse.from_domain(s) for s in suppliers])


class BillingEntityResponse(CoreModel):
    id: int
    legal_name: str
    tax_id: str
    tax_regime: CodedCatalogResponse
    address: AddressResponse
    email: str | None

    @classmethod
    def from_domain(cls, entity: BillingEntity) -> "BillingEntityResponse":
        return cls(
            id=entity.id or 0,
            legal_name=entity.legal_name,
            tax_id=entity.tax_id,
            tax_regime=CodedCatalogResponse.from_domain(entity.tax_regime),
            address=AddressResponse.from_domain(entity.address),
            email=entity.email,
        )


class BillingEntityListResponse(CoreModel):
    items: list[BillingEntityResponse]

    @classmethod
    def from_domain(cls, entities: list[BillingEntity]) -> "BillingEntityListResponse":
        return cls(items=[BillingEntityResponse.from_domain(e) for e in entities])


class AddressRequest(CoreModel):
    """Address captured by the administrator, with the parts in which it is stored."""

    street: str = Field(min_length=1, max_length=255)
    street_number: str = Field(min_length=1, max_length=50)
    interior: str | None = Field(default=None, max_length=100)
    neighborhood: str = Field(min_length=1, max_length=255)
    postal_code: str = Field(min_length=1, max_length=20)
    city: str = Field(min_length=1, max_length=120)
    state: str = Field(min_length=1, max_length=120)
    country: str = Field(default=DEFAULT_COUNTRY, min_length=1, max_length=120)

    def to_domain(self) -> Address:
        return Address(
            street=self.street.strip(),
            street_number=self.street_number.strip(),
            interior=self.interior.strip() if self.interior else None,
            neighborhood=self.neighborhood.strip(),
            postal_code=self.postal_code.strip(),
            city=self.city.strip(),
            state=self.state.strip(),
            country=self.country.strip(),
        )


class SupplierDataRequest(CoreModel):
    """Data of a supplier of the catalog, shared by the creation and the edition."""

    legal_name: str = Field(min_length=1, max_length=LEGAL_NAME_MAX_LENGTH)
    tax_id: str = Field(min_length=1, max_length=TAX_ID_MAX_LENGTH)
    address: AddressRequest
    phone: str | None = Field(default=None, max_length=50)
    email: EmailStr | None = None
    advisor_name: str = Field(min_length=1, max_length=ADVISOR_NAME_MAX_LENGTH)

    @field_validator("tax_id")
    @classmethod
    def _normalize_tax_id(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("legal_name", "advisor_name")
    @classmethod
    def _strip_text(cls, value: str) -> str:
        return value.strip()

    @field_validator("phone")
    @classmethod
    def _strip_phone(cls, value: str | None) -> str | None:
        return value.strip() if value else None


class SupplierCreateRequest(SupplierDataRequest):
    """New supplier of the catalog."""

    def to_domain(self) -> SupplierCreate:
        return SupplierCreate(
            legal_name=self.legal_name,
            tax_id=self.tax_id,
            address=self.address.to_domain(),
            phone=self.phone,
            email=self.email,
            advisor_name=self.advisor_name,
        )


class SupplierUpdateRequest(SupplierDataRequest):
    """Edition of a supplier of the catalog."""

    def to_domain(self, supplier_id: int) -> SupplierUpdate:
        return SupplierUpdate(
            supplier_id=supplier_id,
            legal_name=self.legal_name,
            tax_id=self.tax_id,
            address=self.address.to_domain(),
            phone=self.phone,
            email=self.email,
            advisor_name=self.advisor_name,
        )


class BillingEntityDataRequest(CoreModel):
    """Data of a company that invoices, shared by the creation and the edition."""

    legal_name: str = Field(min_length=1, max_length=LEGAL_NAME_MAX_LENGTH)
    tax_id: str = Field(min_length=1, max_length=TAX_ID_MAX_LENGTH)
    tax_regime_id: int = Field(gt=0)
    address: AddressRequest
    email: EmailStr

    @field_validator("tax_id")
    @classmethod
    def _normalize_tax_id(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("legal_name")
    @classmethod
    def _strip_text(cls, value: str) -> str:
        return value.strip()


class BillingEntityCreateRequest(BillingEntityDataRequest):
    """New company that can invoice the purchase orders."""

    def to_domain(self) -> BillingEntityCreate:
        return BillingEntityCreate(
            legal_name=self.legal_name,
            tax_id=self.tax_id,
            tax_regime_id=self.tax_regime_id,
            address=self.address.to_domain(),
            email=str(self.email),
        )


class BillingEntityUpdateRequest(BillingEntityDataRequest):
    """Edition of a company that can invoice the purchase orders."""

    def to_domain(self, billing_entity_id: int) -> BillingEntityUpdate:
        return BillingEntityUpdate(
            billing_entity_id=billing_entity_id,
            legal_name=self.legal_name,
            tax_id=self.tax_id,
            tax_regime_id=self.tax_regime_id,
            address=self.address.to_domain(),
            email=str(self.email),
        )


class PurchaseOrderItemRequest(CoreModel):
    brand: str = Field(min_length=1, max_length=120)
    model: str = Field(min_length=1, max_length=120)
    version: str = Field(min_length=1, max_length=255)
    model_year: int = Field(ge=MODEL_YEAR_MIN, le=MODEL_YEAR_MAX)
    color: str = Field(min_length=1, max_length=120)
    serial_number: str = Field(min_length=1, max_length=120)
    equipment: str = Field(min_length=1, max_length=500)
    image_url: ImageUrl
    quantity: int = Field(gt=0)
    unit_price: Annotated[Decimal, Field(max_digits=14, decimal_places=2, gt=0)]

    def to_domain(self) -> PurchaseOrderItemCreate:
        return PurchaseOrderItemCreate(
            brand=self.brand,
            model=self.model,
            version=self.version,
            model_year=self.model_year,
            color=self.color,
            serial_number=self.serial_number,
            equipment=self.equipment,
            image_url=self.image_url,
            quantity=self.quantity,
            unit_price=self.unit_price,
        )


class PurchaseOrderDataRequest(CoreModel):
    """The data of an order, shared by the creation and the edition."""

    issued_on: date | None = None
    scheduled_payment_date: date
    contract_number: str | None = Field(
        default=None, max_length=CONTRACT_NUMBER_MAX_LENGTH
    )
    end_user_name: str = Field(min_length=1, max_length=255)
    end_user_tax_id: str = Field(min_length=1, max_length=13)
    end_user_person_type: PersonType
    supplier_id: int = Field(gt=0)
    billing_entity_id: int = Field(gt=0)
    advisor_id: int | None = Field(default=None, gt=0)
    executive_id: int | None = Field(default=None, gt=0)
    asset_type_id: int = Field(gt=0)
    payment_method_id: int = Field(gt=0)
    payment_term_id: int = Field(gt=0)
    cfdi_usage_id: int = Field(gt=0)
    discount: Money = Decimal("0.00")
    item: PurchaseOrderItemRequest

    @field_validator("contract_number")
    @classmethod
    def _strip_contract_number(cls, value: str | None) -> str | None:
        if value is None:
            return None
        trimmed = value.strip()
        return trimmed or None

    def to_data(self) -> PurchaseOrderData:
        return PurchaseOrderData(
            issued_on=self.issued_on,
            scheduled_payment_date=self.scheduled_payment_date,
            contract_number=self.contract_number,
            end_user=EndUserCreate(
                full_name=self.end_user_name.strip(),
                tax_id=self.end_user_tax_id.strip().upper(),
                person_type=self.end_user_person_type,
            ),
            supplier_id=self.supplier_id,
            billing_entity_id=self.billing_entity_id,
            advisor_id=self.advisor_id,
            executive_id=self.executive_id,
            asset_type_id=self.asset_type_id,
            payment_method_id=self.payment_method_id,
            payment_term_id=self.payment_term_id,
            cfdi_usage_id=self.cfdi_usage_id,
            discount=self.discount,
            item=self.item.to_domain(),
        )


class PurchaseOrderCreateRequest(PurchaseOrderDataRequest):
    def to_domain(
        self, *, requested_by_user_id: int, requested_by_name: str
    ) -> PurchaseOrderCreate:
        return PurchaseOrderCreate(
            data=self.to_data(),
            requested_by_user_id=requested_by_user_id,
            requested_by_name=requested_by_name,
        )


class PurchaseOrderUpdateRequest(PurchaseOrderDataRequest):
    status: PurchaseOrderStatus

    def to_domain(self, purchase_order_id: int) -> PurchaseOrderUpdate:
        return PurchaseOrderUpdate(
            purchase_order_id=purchase_order_id,
            status=self.status,
            data=self.to_data(),
        )


class PurchaseOrderItemResponse(CoreModel):
    brand: str
    model: str
    version: str
    model_year: int
    color: str
    serial_number: str
    equipment: str
    image_url: str
    quantity: int
    unit_price: Decimal
    line_total: Decimal

    @classmethod
    def from_domain(cls, item: PurchaseOrderItem) -> "PurchaseOrderItemResponse":
        return cls(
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


class PurchaseOrderResponse(CoreModel):
    id: int
    order_number: str
    contract_number: str | None
    issued_on: date
    scheduled_payment_date: date
    status: PurchaseOrderStatus
    end_user: EndUserResponse
    supplier: SupplierResponse
    billing_entity: BillingEntityResponse
    asset_type: CodedCatalogResponse
    payment_method: CodedCatalogResponse
    payment_term: CodedCatalogResponse
    cfdi_usage: CodedCatalogResponse
    items: list[PurchaseOrderItemResponse]
    subtotal: Decimal
    discount: Decimal
    total: Decimal
    requested_by: str
    created_at: datetime

    @classmethod
    def from_domain(cls, order: PurchaseOrder) -> "PurchaseOrderResponse":
        assert order.id is not None  # always persisted before responding
        return cls(
            id=order.id,
            order_number=order.order_number,
            contract_number=order.contract_number,
            issued_on=order.issued_on,
            scheduled_payment_date=order.scheduled_payment_date,
            status=order.status,
            end_user=EndUserResponse.from_domain(order.end_user),
            supplier=SupplierResponse.from_domain(order.supplier),
            billing_entity=BillingEntityResponse.from_domain(order.billing_entity),
            asset_type=CodedCatalogResponse.from_domain(order.asset_type),
            payment_method=CodedCatalogResponse.from_domain(order.payment_method),
            payment_term=CodedCatalogResponse.from_domain(order.payment_term),
            cfdi_usage=CodedCatalogResponse.from_domain(order.cfdi_usage),
            items=[PurchaseOrderItemResponse.from_domain(i) for i in order.items],
            subtotal=order.subtotal,
            discount=order.discount,
            total=order.total,
            requested_by=order.requested_by_name,
            created_at=order.created_at,
        )


class PurchaseOrderSummaryResponse(CoreModel):
    id: int
    order_number: str
    issued_on: date
    end_user_name: str
    equipment: str
    total: Decimal
    status: PurchaseOrderStatus

    @classmethod
    def from_domain(cls, order: PurchaseOrder) -> "PurchaseOrderSummaryResponse":
        assert order.id is not None
        return cls(
            id=order.id,
            order_number=order.order_number,
            issued_on=order.issued_on,
            end_user_name=order.end_user.full_name,
            equipment=order.equipment_summary,
            total=order.total,
            status=order.status,
        )


class PurchaseOrderPageResponse(CoreModel):
    items: list[PurchaseOrderSummaryResponse]
    total_items: int
    page: int
    size: int

    @classmethod
    def from_domain(
        cls, result: PagedResult[PurchaseOrder]
    ) -> "PurchaseOrderPageResponse":
        return cls(
            items=[PurchaseOrderSummaryResponse.from_domain(o) for o in result.items],
            total_items=result.total_items,
            page=result.page,
            size=result.size,
        )
