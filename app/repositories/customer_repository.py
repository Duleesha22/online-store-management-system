from psycopg import Connection

from app.models.customer import Customer


def _to_customer(row: dict) -> Customer:
    return Customer(**dict(row))


def create_customer(connection: Connection, data: dict) -> Customer:
    row = connection.execute(
        """INSERT INTO customers (full_name, email, contact_number, delivery_address)
           VALUES (%s, %s, %s, %s)
           RETURNING id, full_name, email, contact_number, delivery_address, created_at""",
        (data["full_name"], str(data["email"]), data["contact_number"], data["delivery_address"]),
    ).fetchone()
    return _to_customer(row)


def get_all_customers(connection: Connection) -> list[Customer]:
    rows = connection.execute(
        """SELECT id, full_name, email, contact_number, delivery_address, created_at
           FROM customers ORDER BY id"""
    ).fetchall()
    return [_to_customer(row) for row in rows]


def get_customer_by_id(connection: Connection, customer_id: int) -> Customer | None:
    row = connection.execute(
        """SELECT id, full_name, email, contact_number, delivery_address, created_at
           FROM customers WHERE id = %s""",
        (customer_id,),
    ).fetchone()
    return _to_customer(row) if row else None


def update_customer(connection: Connection, customer_id: int, data: dict) -> Customer | None:
    row = connection.execute(
        """UPDATE customers
           SET full_name = %s, email = %s, contact_number = %s, delivery_address = %s
           WHERE id = %s
           RETURNING id, full_name, email, contact_number, delivery_address, created_at""",
        (data["full_name"], str(data["email"]), data["contact_number"],
         data["delivery_address"], customer_id),
    ).fetchone()
    return _to_customer(row) if row else None


def delete_customer(connection: Connection, customer_id: int) -> bool:
    row = connection.execute(
        "DELETE FROM customers WHERE id = %s RETURNING id", (customer_id,)
    ).fetchone()
    return row is not None
