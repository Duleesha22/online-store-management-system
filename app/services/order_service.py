from collections import OrderedDict
from decimal import Decimal

from fastapi import HTTPException, status

from app.database.connection import get_connection
from app.repositories import customer_repository, order_repository, product_repository
from app.schemas.order_schema import OrderCreate, OrderStatus, OrderStatusUpdate


class OrderService:
    # Cancellation is allowed before an order has been shipped.
    CANCELLABLE_STATUSES = {
        OrderStatus.PENDING.value,
        OrderStatus.CONFIRMED.value,
        OrderStatus.PROCESSING.value,
    }
    ALLOWED_TRANSITIONS = {
        OrderStatus.PENDING.value: {OrderStatus.CONFIRMED.value},
        OrderStatus.CONFIRMED.value: {OrderStatus.PROCESSING.value},
        OrderStatus.PROCESSING.value: {OrderStatus.SHIPPED.value},
        OrderStatus.SHIPPED.value: {OrderStatus.DELIVERED.value},
        OrderStatus.DELIVERED.value: set(),
        OrderStatus.CANCELLED.value: set(),
    }

    def create(self, payload: OrderCreate):
        # Repeated product IDs are combined so each product appears once per order.
        quantities: OrderedDict[int, int] = OrderedDict()
        for item in payload.items:
            quantities[item.product_id] = quantities.get(item.product_id, 0) + item.quantity

        with get_connection() as connection:
            if not customer_repository.get_customer_by_id(connection, payload.customer_id):
                raise HTTPException(status_code=404, detail="Customer not found")

            order_items: list[dict] = []
            total_amount = Decimal("0.00")
            for product_id, quantity in quantities.items():
                # SELECT ... FOR UPDATE prevents concurrent orders from overselling stock.
                product = product_repository.get_product_for_update(connection, product_id)
                if not product:
                    raise HTTPException(
                        status_code=404, detail=f"Product {product_id} not found"
                    )
                if quantity > product.stock_quantity:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=(
                            f"Insufficient stock for '{product.product_name}'. "
                            f"Available: {product.stock_quantity}, requested: {quantity}"
                        ),
                    )

                subtotal = product.price * quantity
                total_amount += subtotal
                order_items.append(
                    {
                        "product_id": product_id,
                        "quantity": quantity,
                        "unit_price": product.price,
                        "subtotal": subtotal,
                    }
                )

            # Order, order items and stock changes are committed as one transaction.
            return order_repository.create_order(
                connection, payload.customer_id, total_amount, order_items
            )

    def get_all(self):
        with get_connection() as connection:
            return order_repository.get_all_orders(connection)

    def get_by_id(self, order_id: int):
        with get_connection() as connection:
            order = order_repository.get_order_by_id(connection, order_id)
            if not order:
                raise HTTPException(status_code=404, detail="Order not found")
            return order

    def get_by_customer(self, customer_id: int):
        with get_connection() as connection:
            if not customer_repository.get_customer_by_id(connection, customer_id):
                raise HTTPException(status_code=404, detail="Customer not found")
            return order_repository.get_orders_by_customer(connection, customer_id)

    def update_status(self, order_id: int, payload: OrderStatusUpdate):
        new_status = payload.status.value
        with get_connection() as connection:
            order = order_repository.get_order_by_id(
                connection, order_id, for_update=True
            )
            if not order:
                raise HTTPException(status_code=404, detail="Order not found")
            allowed = self.ALLOWED_TRANSITIONS[order.order_status]
            if new_status not in allowed:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Cannot change order status from {order.order_status} to {new_status}",
                )
            return order_repository.update_order_status(connection, order_id, new_status)

    def cancel(self, order_id: int):
        with get_connection() as connection:
            order = order_repository.get_order_by_id(
                connection, order_id, for_update=True
            )
            if not order:
                raise HTTPException(status_code=404, detail="Order not found")
            if order.order_status not in self.CANCELLABLE_STATUSES:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Only orders that have not been shipped can be cancelled",
                )

            # Restore every line's quantity before marking the order cancelled.
            for item in order.items:
                product_repository.increase_stock(
                    connection, item.product_id, item.quantity
                )
            return order_repository.update_order_status(
                connection, order_id, OrderStatus.CANCELLED.value
            )
