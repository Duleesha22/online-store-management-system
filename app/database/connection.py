"""PostgreSQL connection management (Psycopg 3, raw SQL only)."""

import os
from contextlib import contextmanager
from typing import Iterator

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row
from psycopg import Connection


@contextmanager
def get_connection() -> Iterator[Connection]:
    """Yield a PostgreSQL connection and commit/rollback it safely.

    Psycopg's connection context manager commits on success, rolls back on
    exceptions, and closes the connection when the context exits. This also
    provides the transaction boundary used by order creation/cancellation.
    """
    load_dotenv()
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError(
            "DATABASE_URL is not configured. Copy .env.example to .env and set it."
        )

    with psycopg.connect(database_url, row_factory=dict_row) as connection:
        yield connection
