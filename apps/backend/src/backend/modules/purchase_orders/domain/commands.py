from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from backend.modules.purchase_orders.domain.models import (
    PersonType,
    PurchaseOrderStatus,
)


@dataclass(frozen=True, slots=True)
class PurchaseOrderItemCreate:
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


@dataclass(frozen=True, slots=True)
class EndUserCreate:
    """End user of the order: captured by name, tax id and person type."""

    full_name: str
    tax_id: str
    person_type: PersonType


@dataclass(frozen=True, slots=True)
class PurchaseOrderData:
    """The data of an order, shared by the creation and the edition."""

    issued_on: date | None
    scheduled_payment_date: date
    contract_number: str | None
    end_user: EndUserCreate
    supplier_id: int
    billing_entity_id: int
    advisor_id: int | None
    executive_id: int | None
    asset_type_id: int
    payment_method_id: int
    payment_term_id: int
    cfdi_usage_id: int
    discount: Decimal
    item: PurchaseOrderItemCreate


@dataclass(frozen=True, slots=True)
class PurchaseOrderCreate:
    data: PurchaseOrderData
    requested_by_user_id: int
    requested_by_name: str


@dataclass(frozen=True, slots=True)
class PurchaseOrderUpdate:
    purchase_order_id: int
    status: PurchaseOrderStatus
    data: PurchaseOrderData
