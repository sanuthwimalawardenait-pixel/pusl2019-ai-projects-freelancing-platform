"""
helpers.py - Small shared helpers: CSRF protection, input checks,
friendly database error messages and "who is using the page".
"""

import os
import re
import secrets

from flask import abort, request, session

# ---------------------------------------------------------------------------
# DEMO_MODE = True shows an "Acting as freelancer" picker and opens the admin
# page without a login, because login belongs to Member 1 (and admin login to
# Member 6). Set DEMO_MODE=false in .env once the real login sets the session.
# ---------------------------------------------------------------------------
DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() != "false"


# ---------- CSRF protection for every POST form ----------

def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


def check_csrf():
    """Stop the request if the form token is missing or wrong."""
    sent = request.form.get("csrf", "")
    if not secrets.compare_digest(session.get("csrf", ""), sent):
        abort(400, "Invalid form token. Go back, refresh the page and try again.")


# ---------- Input validation ----------

MONEY_RE = re.compile(r"^\d{1,8}(\.\d{1,2})?$")


def to_int(value):
    """A whole number, or None if the value is empty or not a whole number."""
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def to_money(value):
    """A money string (>= 0, max 2 decimals), or None if invalid."""
    value = (value or "").strip()
    return value if MONEY_RE.match(value) else None


# ---------- Friendly database errors ----------

def friendly_db_error(err, context="item"):
    """
    Turns a mysql.connector error into a message a normal user understands.
    err.errno is the MySQL/MariaDB error number.
    """
    code = getattr(err, "errno", 0)
    if code == 1062:   # duplicate primary key or UNIQUE value
        return f"That {context} already exists, so it was not added again."
    if code == 1451:   # parent row still used by a child (ON DELETE RESTRICT)
        return f"This {context} is still in use, so it cannot be deleted. Deactivate it instead."
    if code == 1452:   # child row points to a parent that does not exist
        return "The selected record does not exist any more. Refresh the page and try again."
    if code in (3819, 4025):  # CHECK constraint failed (MySQL 8 / MariaDB)
        return f"One of the values is outside the allowed range for this {context}."
    if code == 1048:   # NOT NULL column got NULL
        return "A required field was left empty."
    if code == 1406:   # value longer than the column allows
        return "One of the values is too long."
    print("DB error:", err)
    return "Something went wrong while saving. Please try again."


# ---------- Who is using the page ----------

def current_freelancer_id():
    """
    The logged-in freelancer's id.
    - Member 1's login should set session["freelancer_id"].
    - Member 4's temporary "act as" login (role = freelancer, user_id) also works.
    - In DEMO_MODE the picker on my pages can choose one (?freelancer_id=8).
    """
    if DEMO_MODE:
        picked = to_int(request.args.get("freelancer_id"))
        if picked is not None:
            session["demo_freelancer_id"] = picked
        if session.get("demo_freelancer_id"):
            return session["demo_freelancer_id"]
    if session.get("freelancer_id"):
        return session["freelancer_id"]
    if session.get("role") == "freelancer" and session.get("user_id"):
        return session["user_id"]
    return session.get("demo_freelancer_id") if DEMO_MODE else None


def is_admin():
    return DEMO_MODE or session.get("role") == "admin"
