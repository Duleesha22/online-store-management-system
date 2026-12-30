from psycopg import Connection

from app.models.order import Order, OrderItem


def _to_order(row: dict, items: list[OrderItem] | None = None) -> Order:
    return Order(**dict(row), items=items or [])


def get_order_items(connection: Connection, order_id: int) -> list[OrderItem]:
    rows = connection.execute(
        """SELECT oi.id, oi.order_id, oi.product_id, p.product_name,
                  oi.quantity, oi.unit_price, oi.subtotal
           FROM order_items AS oi
           JOIN products AS p ON p.id = oi.product_id
           WHERE oi.order_id = %s
           ORDER BY oi.id""",
        (order_id,),
    ).fetchall()
    return [OrderItem(**dict(row)) for row in rows]


def get_order_by_id(
    connection: Connection, order_id: int, *, for_update: bool = False
) -> Order | None:
    lock_clause = " FOR UPDATE" if for_update else ""
    row = connection.execute(
        """SELECT id, customer_id, order_date, total_amount, order_status
           FROM orders WHERE id = %s""" + lock_clause,
        (order_id,),
    ).fetchone()
    if not row:
        return None
    return _to_order(row, get_order_items(connection, order_id))


def get_all_orders(connection: Connection) -> list[Order]:
    rows = connection.execute(
        """SELECT id, customer_id, order_date, total_amount, order_status
           FROM orders ORDER BY order_date DESC, id DESC"""
    ).fetchall()
    return [
        _to_order(row, get_order_items(connection, row["id"])) for row in rows
    ]


def get_orders_by_customer(connection: Connection, customer_id: int) -> list[Order]:
    rows = connection.execute(
        """SELECT id, customer_id, order_date, total_amount, order_status
           FROM orders WHERE customer_id = %s
           ORDER BY order_date DESC, id DESC""",
        (customer_id,),
    ).fetchall()
    return [
        _to_order(row, get_order_items(connection, row["id"])) for row in rows
    ]


def create_order(
    connection: Connection,
    customer_id: int,
    total_amount,
    items: list[dict],
) -> Order:
    order_row = connection.execute(
        """INSERT INTO orders (customer_id, total_amount, order_status)
           VALUES (%s, %s, 'Pending')
           RETURNING id, customer_id, order_date, total_amount, order_status""",
        (customer_id, total_amount),
    ).fetchone()
    order_id = order_row["id"]

    for item in items:
        connection.execute(
            """INSERT INTO order_items (order_id, product_id, quantity, unit_price, subtotal)
               VALUES (%s, %s, %s, %s, %s)""",
            (order_id, item["product_id"], item["quantity"],
             item["unit_price"], item["subtotal"]),
        )

    # Stock is decremented inside the same transaction as the order and items.
    for item in items:
        connection.execute(
            "UPDATE products SET stock_quantity = stock_quantity - %s WHERE id = %s",
            (item["quantity"], item["product_id"]),
        )

    return get_order_by_id(connection, order_id)


def update_order_status(connection: Connection, order_id: int, status: str) -> Order | None:
    row = connection.execute(
        """UPDATE orders SET order_status = %s WHERE id = %s
           RETURNING id, customer_id, order_date, total_amount, order_status""",
        (status, order_id),
    ).fetchone()
    return _to_order(row, get_order_items(connection, order_id)) if row else None
