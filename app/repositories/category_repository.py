from psycopg import Connection

from app.models.category import Category


def _to_category(row: dict) -> Category:
    return Category(**dict(row))


def create_category(connection: Connection, data: dict) -> Category:
    row = connection.execute(
        """INSERT INTO categories (category_name, description)
           VALUES (%s, %s)
           RETURNING id, category_name, description, created_at""",
        (data["category_name"], data.get("description")),
    ).fetchone()
    return _to_category(row)


def get_all_categories(connection: Connection) -> list[Category]:
    rows = connection.execute(
        "SELECT id, category_name, description, created_at FROM categories ORDER BY id"
    ).fetchall()
    return [_to_category(row) for row in rows]


def get_category_by_id(connection: Connection, category_id: int) -> Category | None:
    row = connection.execute(
        """SELECT id, category_name, description, created_at
           FROM categories WHERE id = %s""",
        (category_id,),
    ).fetchone()
    return _to_category(row) if row else None


def update_category(connection: Connection, category_id: int, data: dict) -> Category | None:
    row = connection.execute(
        """UPDATE categories SET category_name = %s, description = %s
           WHERE id = %s
           RETURNING id, category_name, description, created_at""",
        (data["category_name"], data.get("description"), category_id),
    ).fetchone()
    return _to_category(row) if row else None


def delete_category(connection: Connection, category_id: int) -> bool:
    row = connection.execute(
        "DELETE FROM categories WHERE id = %s RETURNING id", (category_id,)
    ).fetchone()
    return row is not None
