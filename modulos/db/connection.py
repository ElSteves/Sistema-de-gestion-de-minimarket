from contextlib import contextmanager

from modulos.db.config import get_connection_string


class DatabaseUnavailable(RuntimeError):
    pass


def _import_pyodbc():
    try:
        import pyodbc
    except ImportError as exc:
        raise DatabaseUnavailable(
            "pyodbc no está instalado. Instale las dependencias con: pip install -r requirements.txt"
        ) from exc
    return pyodbc


@contextmanager
def get_connection():
    pyodbc = _import_pyodbc()
    try:
        conn = pyodbc.connect(get_connection_string(), timeout=5)
    except pyodbc.Error as exc:
        raise DatabaseUnavailable(f"No se pudo conectar a SQL Server: {exc}") from exc

    try:
        yield conn
    finally:
        conn.close()


def fetch_all(query, params=None):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, *(params or []))
        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def fetch_one(query, params=None):
    rows = fetch_all(query, params)
    return rows[0] if rows else None


def execute(query, params=None):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, *(params or []))
        conn.commit()
