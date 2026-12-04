"""
db.py – Database connection helper and context manager.
Reads connection settings from environment variables (loaded via .env).
Provides get_db() which returns a connection, and a close_db() teardown.
All calling code should use parameterised queries (%s placeholders).
"""

import os
import mysql.connector
from mysql.connector import Error


def get_connection():
    """Create and return a new database connection using .env settings."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "ai_freelance_platform"),
        autocommit=False,  # We manage transactions explicitly
    )


def query(sql, params=None, fetchone=False, fetchall=False):
    """
    Run a SELECT query and return results.
    - fetchone=True  → returns a single dict or None
    - fetchall=True  → returns a list of dicts
    Uses a dictionary cursor so columns are accessible by name.
    """
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        if fetchone:
            return cur.fetchone()
        if fetchall:
            return cur.fetchall()
        return None
    finally:
        cur.close()
        conn.close()


def execute(sql, params=None):
    """
    Run an INSERT / UPDATE / DELETE and commit.
    Returns the lastrowid (useful after INSERT).
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params or ())
        conn.commit()
        return cur.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def call_procedure(proc_name, args):
    """
    Call a stored procedure and return the OUT parameter value.
    For sp_create_project: args is a tuple of IN values.
    We use session variables to retrieve the OUT parameter.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        # Build the CALL statement with %s placeholders + @out variable
        placeholders = ",".join(["%s"] * len(args))
        call_sql = f"CALL {proc_name}({placeholders}, @new_id)"
        cur.execute(call_sql, args)
        conn.commit()
        # Retrieve the OUT parameter
        cur.execute("SELECT @new_id AS new_id")
        row = cur.fetchone()
        return row[0] if row else None
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def execute_transaction(statements):
    """
    Execute a list of (sql, params) tuples inside one transaction.
    Commits if all succeed; rolls back on any error.
    Returns the lastrowid of the last statement.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        last_id = None
        for sql, params in statements:
            cur.execute(sql, params or ())
            last_id = cur.lastrowid
        conn.commit()
        return last_id
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()
