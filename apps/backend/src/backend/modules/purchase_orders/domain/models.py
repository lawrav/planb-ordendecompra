from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum


class PurchaseOrderStatus(str, Enum):
    """Order status. It is stored as data: it triggers no notices nor approvals."""

    DRAFT = "draft"
    SENT = "sent"
    AUTHORIZED = "authorized"
    CANCELLED = "cancelled"


class PersonType(str, Enum):
    """Person type of the end user."""

    PERSONA_MORAL = "PM"
    PERSONA_FISICA = "PF"


@dataclass(frozen=True, slots=True)
class Advisor:
    id: int | None
    name: str
    email: str | None


@dataclass(frozen=True, slots=True)
class CompanyExecutive:
    id: int | None
    name: str
    email: str | None


@dataclass(frozen=True, slots=True)
class CodedCatalogEntry:
    """Catalog entry identified by an official code (payment method, payment term...)."""

    id: int | None
    code: str
    name: str


@dataclass(frozen=True, slots=True)
class TaxRegime(CodedCatalogEntry):
    pass


@dataclass(frozen=True, slots=True)
class PaymentMethod(CodedCatalogEntry):
    pass


@dataclass(frozen=True, slots=True)
class PaymentTerm(CodedCatalogEntry):
    pass


@dataclass(frozen=True, slots=True)
class CfdiUsage(CodedCatalogEntry):
    pass


@dataclass(frozen=True, slots=True)
class AssetType(CodedCatalogEntry):
    pass


@dataclass(frozen=True, slots=True)
class EndUser:
    id: int | None
    tax_id: str
    full_name: str
    contract_number: str | None
    person_type: PersonType


@dataclass(frozen=True, slots=True)
class Address:
    """Fiscal address of a supplier or a billing entity, kept in its parts."""

    street: str | None = None
    street_number: str | None = None
    interior: str | None = None
    neighborhood: str | None = None
    postal_code: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None

    @property
    def lines(self) -> list[str]:
        """Address as loose lines, the way it is printed on the PDF."""
        lines: list[str] = []
        street_line = " ".join(
            part for part in (self.street, self.street_number) if part
        )
        if street_line:
            lines.append(street_line)
        if self.interior:
            lines.append(self.interior)
        if self.neighborhood:
            lines.append(self.neighborhood)
        locality = " ".join(part for part in (self.postal_code, self.city) if part)
        if locality:
            lines.append(locality)
        if self.state:
            lines.append(self.state)
        if self.country:
            lines.append(self.country)
        return lines


@dataclass(frozen=True, slots=True)
class Supplier:
    id: int | None
    legal_name: str
    tax_id: str
    address: Address
    phone: str | None
    email: str | None
    contract_number: str | None
    advisor: Advisor | None
    executive: CompanyExecutive | None


@dataclass(frozen=True, slots=True)
class BillingEntity:
    id: int | None
    legal_name: str
    tax_id: str
    tax_regime: TaxRegime
    address: Address
    email: str | None


@dataclass(frozen=True, slots=True)
class PurchaseOrderItem:
    id: int | None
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


@dataclass(frozen=True, slots=True)
class PurchaseOrder:
    id: int | None
    order_number: str
    contract_number: str | None
    issued_on: date
    scheduled_payment_date: date
    status: PurchaseOrderStatus
    end_user: EndUser
    supplier: Supplier
    billing_entity: BillingEntity
    asset_type: AssetType
    payment_method: PaymentMethod
    payment_term: PaymentTerm
    cfdi_usage: CfdiUsage
    items: list[PurchaseOrderItem]
    subtotal: Decimal
    discount: Decimal
    total: Decimal
    requested_by_user_id: int | None
    requested_by_name: str
    created_at: datetime
    updated_at: datetime

    @property
    def equipment_summary(self) -> str:
        """Brand and model of the first line, used by the history list."""
        if not self.items:
            return ""
        item = self.items[0]
        return f"{item.brand} {item.model}"
