"""Member 6 administration and reporting interface for ai_freelance_platform."""

import os
import secrets

from datetime import date
from functools import wraps

import mysql.connector
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or os.urandom(32)

ACCOUNT_TABLES = {
    "freelancers": ("freelancer", "freelancer_id", "first_name, last_name, email, account_status"),
    "clients": ("client", "client_id", "first_name, last_name, email, account_status"),
}
VALID_ACCOUNT_STATUSES = {"Active", "Suspended", "Inactive"}


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "ai_freelance_platform"),
    )


def query(sql, params=()):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()


def csrf_token():
    token = session.get("_csrf_token")
    if token is None:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


@app.context_processor
def inject_csrf_token():
    return {"csrf_token": csrf_token}


@app.before_request
def protect_post_requests():
    if request.method == "POST":
        supplied = request.form.get("csrf_token", "")
        expected = session.get("_csrf_token", "")
        if not expected or not secrets.compare_digest(supplied, expected):
            abort(400)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "admin_id" not in session:
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


@app.get("/login")
def login():
    if "admin_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.post("/login")
def login_post():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "SELECT admin_id, full_name, email, password_hash, account_status "
            "FROM `admin` WHERE LOWER(email) = %s LIMIT 1",
            (email,),
        )
        admin = cur.fetchone()
    finally:
        cur.close()
        conn.close()

    if not admin or admin["account_status"] != "Active" or not check_password_hash(admin["password_hash"], password):
        flash("Sign-in failed. Check your details or contact an administrator.", "error")
        return render_template("login.html"), 401

    session.clear()
    session["admin_id"] = admin["admin_id"]
    session["admin_name"] = admin["full_name"]
    return redirect(request.args.get("next") or url_for("dashboard"))


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.get("/")
@login_required
def dashboard():
    counts = {}
    for key, table in {
        "freelancers": "freelancer",
        "clients": "client",
        "projects": "Project",
        "proposals": "Proposal",
        "assignments": "Project_Assignment",
        "payments": "Payment",
    }.items():
        rows = query(f"SELECT COUNT(*) AS n FROM {table}")
        counts[key] = rows[0]["n"]
    total = query("SELECT COALESCE(SUM(amount_paid), 0) AS n FROM Payment WHERE payment_status = 'Completed'")
    counts["completed_payment_total"] = total[0]["n"]
    recent = query(
        "SELECT project_id, title, status, posted_date FROM Project "
        "ORDER BY posted_date DESC, project_id DESC LIMIT 5"
    )
    return render_template("dashboard.html", counts=counts, recent=recent)


@app.get("/accounts/<kind>")
@login_required
def accounts(kind):
    if kind not in ACCOUNT_TABLES:
        return "Not found", 404
    table, key, columns = ACCOUNT_TABLES[kind]
    rows = query(f"SELECT {key}, {columns} FROM {table} ORDER BY {key}")
    return render_template("accounts.html", kind=kind, rows=rows, key=key)


@app.post("/accounts/<kind>/<int:record_id>/status")
@login_required
def update_account_status(kind, record_id):
    if kind not in ACCOUNT_TABLES:
        return "Not found", 404
    status = request.form.get("account_status", "")
    if status not in VALID_ACCOUNT_STATUSES:
        flash("Choose a valid account status.", "error")
        return redirect(url_for("accounts", kind=kind))
    table, key, _ = ACCOUNT_TABLES[kind]
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(f"UPDATE {table} SET account_status = %s WHERE {key} = %s", (status, record_id))
        if cur.rowcount != 1:
            conn.rollback()
            flash("The account was not found.", "error")
        else:
            conn.commit()
            flash("Account status updated.", "success")
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("accounts", kind=kind))


@app.get("/projects")
@login_required
def projects():
    rows = query(
        "SELECT p.project_id, p.title, p.status, p.budget, p.posted_date, "
        "CONCAT(c.first_name, ' ', c.last_name) AS client_name "
        "FROM Project p JOIN client c ON c.client_id = p.client_id "
        "ORDER BY p.posted_date DESC, p.project_id DESC"
    )
    return render_template("projects.html", rows=rows)


@app.get("/payments")
@login_required
def payments():
    rows = query(
        "SELECT pay.payment_id, pay.payment_date, pay.amount_paid, pay.payment_status, "
        "p.project_id, p.title, pa.assignment_id "
        "FROM Payment pay JOIN Project_Assignment pa ON pa.assignment_id = pay.assignment_id "
        "JOIN Project p ON p.project_id = pa.project_id "
        "ORDER BY pay.payment_date DESC, pay.payment_id DESC LIMIT 200"
    )
    return render_template("payments.html", rows=rows)


@app.route("/reports", methods=["GET", "POST"])
@login_required
def reports():
    results = []
    columns = []
    report_type = request.form.get("report_type", "PROJECTS").upper()
    start_text = request.form.get("start_date", "").strip()
    end_text = request.form.get("end_date", "").strip()
    status = request.form.get("status", "").strip() or None
    if request.method == "POST":
        try:
            start_date = date.fromisoformat(start_text) if start_text else None
            end_date = date.fromisoformat(end_text) if end_text else None
        except ValueError:
            flash("Enter valid start and end dates.", "error")
            return render_template(
                "reports.html", results=results, columns=columns, report_type=report_type,
                start_date=start_text, end_date=end_text, status=status or "",
            ), 400
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True, buffered=True)
            cur.execute("CALL sp_generate_report(%s, %s, %s, %s)", (report_type, start_date, end_date, status))
            if cur.with_rows:
                columns = [item[0] for item in cur.description]
                results = cur.fetchall()
            while cur.nextset():
                if cur.with_rows:
                    columns = [item[0] for item in cur.description]
                    results = cur.fetchall()
        except mysql.connector.Error as error:
            # SQLSTATE 45000 is a validation SIGNAL raised by sp_generate_report; show its message.
            if error.sqlstate != "45000":
                raise
            flash(error.msg, "error")
            return render_template(
                "reports.html", results=[], columns=[], report_type=report_type,
                start_date=start_text, end_date=end_text, status=status or "",
            ), 400
        finally:
            cur.close()
            conn.close()
    return render_template(
        "reports.html", results=results, columns=columns, report_type=report_type,
        start_date=start_text, end_date=end_text, status=status or "",
    )


@app.errorhandler(mysql.connector.Error)
def database_error(error):
    app.logger.exception("Database request failed")
    return render_template("error.html"), 503


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1", port=5006)  # distinct port per module
