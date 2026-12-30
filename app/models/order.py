from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal


@dataclass
class OrderItem:
    id: int
    order_id: int
    product_id: int
    quantity: int
    unit_price: Decimal
    subtotal: Decimal
    product_name: str | None = None


@dataclass
class Order:
    id: int
    customer_id: int
    order_date: datetime
    total_amount: Decimal
    order_status: str
    items: list[OrderItem] = field(default_factory=list)
