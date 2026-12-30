from psycopg import Connection

from app.models.product import Product


def _to_product(row: dict) -> Product:
    return Product(**dict(row))


def create_product(connection: Connection, data: dict) -> Product:
    row = connection.execute(
        """
        INSERT INTO products (product_name, description, price, stock_quantity, category_id)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id, product_name, description, price, stock_quantity, category_id, created_at
        """,
        (data["product_name"], data.get("description"), data["price"],
         data["stock_quantity"], data["category_id"]),
    ).fetchone()
    return _to_product(row)


def get_all_products(connection: Connection) -> list[Product]:
    rows = connection.execute(
        """SELECT id, product_name, description, price, stock_quantity, category_id, created_at
           FROM products ORDER BY id"""
    ).fetchall()
    return [_to_product(row) for row in rows]


def get_product_by_id(connection: Connection, product_id: int) -> Product | None:
    row = connection.execute(
        """SELECT id, product_name, description, price, stock_quantity, category_id, created_at
           FROM products WHERE id = %s""",
        (product_id,),
    ).fetchone()
    return _to_product(row) if row else None


def get_product_for_update(connection: Connection, product_id: int) -> Product | None:
    row = connection.execute(
        """SELECT id, product_name, description, price, stock_quantity, category_id, created_at
           FROM products WHERE id = %s FOR UPDATE""",
        (product_id,),
    ).fetchone()
    return _to_product(row) if row else None


def get_products_by_category(connection: Connection, category_id: int) -> list[Product]:
    rows = connection.execute(
        """SELECT id, product_name, description, price, stock_quantity, category_id, created_at
           FROM products WHERE category_id = %s ORDER BY id""",
        (category_id,),
    ).fetchall()
    return [_to_product(row) for row in rows]


def update_product(connection: Connection, product_id: int, data: dict) -> Product | None:
    row = connection.execute(
        """UPDATE products
           SET product_name = %s, description = %s, price = %s,
               stock_quantity = %s, category_id = %s
           WHERE id = %s
           RETURNING id, product_name, description, price, stock_quantity, category_id, created_at""",
        (data["product_name"], data.get("description"), data["price"],
         data["stock_quantity"], data["category_id"], product_id),
    ).fetchone()
    return _to_product(row) if row else None


def delete_product(connection: Connection, product_id: int) -> bool:
    row = connection.execute(
        "DELETE FROM products WHERE id = %s RETURNING id", (product_id,)
    ).fetchone()
    return row is not None


def decrease_stock(connection: Connection, product_id: int, quantity: int) -> None:
    connection.execute(
        "UPDATE products SET stock_quantity = stock_quantity - %s WHERE id = %s",
        (quantity, product_id),
    )


def increase_stock(connection: Connection, product_id: int, quantity: int) -> None:
    connection.execute(
        "UPDATE products SET stock_quantity = stock_quantity + %s WHERE id = %s",
        (quantity, product_id),
    )
