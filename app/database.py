"""Single database connection module — pyodbc to SQL Server HomestayVT."""

import pyodbc
from contextlib import contextmanager
from decimal import Decimal
from app.config import settings


def get_connection() -> pyodbc.Connection:
    return pyodbc.connect(settings.connection_string, autocommit=False)


@contextmanager
def get_db():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _row_to_dict(columns: list, row) -> dict:
    """Convert pyodbc Row to dict, casting Decimal to Decimal (keep precision)."""
    d = {}
    for col, val in zip(columns, row):
        if isinstance(val, Decimal):
            d[col] = val  # keep as Decimal
        else:
            d[col] = val
    return d


def fetch_one(sql: str, params: tuple = ()) -> dict | None:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        columns = [col[0] for col in cursor.description] if cursor.description else []
        row = cursor.fetchone()
        return _row_to_dict(columns, row) if row else None


def fetch_all(sql: str, params: tuple = ()) -> list[dict]:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        columns = [col[0] for col in cursor.description] if cursor.description else []
        return [_row_to_dict(columns, row) for row in cursor.fetchall()]


def execute(sql: str, params: tuple = ()) -> int:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        return cursor.rowcount