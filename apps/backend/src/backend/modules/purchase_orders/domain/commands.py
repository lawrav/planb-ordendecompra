from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from backend.modules.purchase_orders.domain.models import PurchaseOrderStatus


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
class PurchaseOrderCreate:
    order_number: str
    issued_on: date | None
    scheduled_payment_date: date
    status: PurchaseOrderStatus
    end_user_id: int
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
    requested_by_user_id: int
    requested_by_name: str
