"""
db.py - Database connection for Member 3 (AI Skills and Services).

One MySQL connection per web request, kept in Flask's `g` and closed when
the request ends. Settings come from environment variables (.env); the
defaults match a standard XAMPP install (user root, empty password).

Every query in this module uses %s placeholders (parameterised queries),
so user input is never pasted into the SQL text (prevents SQL injection).
"""

import os

import mysql.connector
from flask import g


def get_db():
    """Return this request's connection, opening it on first use."""
    if "m3_db" not in g:
        g.m3_db = mysql.connector.connect(
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "ai_freelance_platform"),
            autocommit=False,  # writes are committed explicitly
        )
    return g.m3_db


def close_db(exc=None):
    """Teardown: close the request's connection (rolls back anything uncommitted)."""
    conn = g.pop("m3_db", None)
    if conn is not None:
        conn.close()


def query(sql, params=None, one=False):
    """Run a SELECT and return a list of dicts (or one dict / None if one=True)."""
    cur = get_db().cursor(dictionary=True)
    try:
        cur.execute(sql, params or ())
        rows = cur.fetchall()
    finally:
        cur.close()
    if one:
        return rows[0] if rows else None
    return rows


def execute(sql, params=None):
    """Run INSERT / UPDATE / DELETE, commit, and return the number of rows changed."""
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(sql, params or ())
        conn.commit()
        return cur.rowcount
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
