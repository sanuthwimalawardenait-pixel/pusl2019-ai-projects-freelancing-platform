# Member 2 - Client and Organization module (Flask + MySQL)
# Parts of this code were generated with Claude (Anthropic) on 5 December 2026
# and adapted by Pavindu.
import os
import bcrypt
import mysql.connector
from mysql.connector import errors
from flask import Flask, render_template, request, redirect, session, flash, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")


def get_db():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        port=int(os.environ.get("DB_PORT", "3306")),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),  # never type your password in this file
        database=os.environ.get("DB_NAME", "ai_freelance_platform"),
    )


def query(sql, params=(), one=False, write=False):
    """Run one SQL statement. Always uses %s placeholders (parameterised queries)."""
    db = get_db()
    try:
        cur = db.cursor(dictionary=True)
        cur.execute(sql, params)
        if write:
            db.commit()
            return cur.lastrowid
        return cur.fetchone() if one else cur.fetchall()
    finally:
        db.close()


def db_error_message(e):
    """Turn a database error into a friendly message."""
    if e.errno == 1062:
        return "That value is already in use (duplicate)."
    if e.errno == 1452:
        return "That organization does not exist."
    if e.errno == 3819:
        return "One of the values is not allowed. Please check your input."
    return "Could not save. Please check your input."


@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    orgs = query("SELECT organization_id, organization_name FROM organization ORDER BY organization_name")
    if request.method == "POST":
        f = request.form
        first = f.get("first_name", "").strip()
        last = f.get("last_name", "").strip()
        email = f.get("email", "").strip().lower()
        password = f.get("password", "")
        org_id = f.get("organization_id") or None
        client_type = "Organization" if org_id else "Individual"

        if not (first and last and email) or len(password) < 8:
            flash("Fill in all required fields. Password needs at least 8 characters.")
            return render_template("register.html", orgs=orgs)

        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        try:
            query(
                """INSERT INTO client
                   (first_name, last_name, email, password_hash, phone, country, client_type, organization_id)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (first, last, email, hashed, f.get("phone") or None, f.get("country") or None,
                 client_type, org_id),
                write=True,
            )
            flash("Registered successfully. Please log in.")
            return redirect(url_for("login"))
        except errors.IntegrityError as e:
            flash("That email is already registered." if e.errno == 1062 else db_error_message(e))
        except errors.DatabaseError as e:
            flash(db_error_message(e))
    return render_template("register.html", orgs=orgs)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        row = query(
            "SELECT client_id, password_hash, account_status FROM client WHERE email = %s",
            (email,), one=True,
        )
        ok = False
        if row:
            try:
                ok = bcrypt.checkpw(password.encode(), row["password_hash"].encode())
            except ValueError:  # a row without a real hash can never log in
                ok = False
        if not ok:
            flash("Wrong email or password.")
        elif row["account_status"] == "Inactive":
            flash("This account is inactive.")
        else:
            session["client_id"] = row["client_id"]
            return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
def dashboard():
    cid = session.get("client_id")
    if not cid:
        return redirect(url_for("login"))
    client = query(
        """SELECT c.*, o.organization_name
           FROM client c LEFT JOIN organization o ON c.organization_id = o.organization_id
           WHERE c.client_id = %s""",
        (cid,), one=True,
    )
    try:
        projects = query(
            "SELECT project_id, title, budget, status FROM Project WHERE client_id = %s ORDER BY posted_date DESC",
            (cid,),
        )
    except errors.DatabaseError:
        projects = []
        flash("Projects are not available yet.")
    return render_template("dashboard.html", client=client, projects=projects)


@app.route("/profile", methods=["GET", "POST"])
def profile():
    cid = session.get("client_id")
    if not cid:
        return redirect(url_for("login"))
    if request.method == "POST":
        f = request.form
        first, last = f.get("first_name", "").strip(), f.get("last_name", "").strip()
        if not (first and last):
            flash("First and last name are required.")
        else:
            try:
                query(
                    "UPDATE client SET first_name=%s, last_name=%s, phone=%s, country=%s WHERE client_id=%s",
                    (first, last, f.get("phone") or None, f.get("country") or None, cid),
                    write=True,
                )
                flash("Profile updated.")
            except errors.DatabaseError as e:
                flash(db_error_message(e))
    client = query("SELECT * FROM client WHERE client_id = %s", (cid,), one=True)
    return render_template("profile.html", client=client)


@app.route("/organization", methods=["GET", "POST"])
def organization():
    cid = session.get("client_id")
    if not cid:
        return redirect(url_for("login"))
    client = query("SELECT organization_id FROM client WHERE client_id = %s", (cid,), one=True)
    org_id = client["organization_id"]
    if request.method == "POST":
        f = request.form
        name = f.get("organization_name", "").strip()
        values = (name, f.get("industry") or None, f.get("website") or None,
                  f.get("country") or None, f.get("contact_email") or None)
        if not name:
            flash("Organization name is required.")
        else:
            try:
                if org_id:
                    query(
                        """UPDATE organization SET organization_name=%s, industry=%s, website=%s,
                           country=%s, contact_email=%s WHERE organization_id=%s""",
                        values + (org_id,), write=True,
                    )
                else:
                    org_id = query(
                        """INSERT INTO organization
                           (organization_name, industry, website, country, contact_email)
                           VALUES (%s, %s, %s, %s, %s)""",
                        values, write=True,
                    )
                    query(
                        "UPDATE client SET organization_id=%s, client_type='Organization' WHERE client_id=%s",
                        (org_id, cid), write=True,
                    )
                flash("Organization saved.")
            except errors.DatabaseError as e:
                flash(db_error_message(e))
    org = query("SELECT * FROM organization WHERE organization_id = %s", (org_id,), one=True) if org_id else None
    return render_template("organization.html", org=org)


@app.route("/post-project")
def post_project():
    """Suspended or inactive clients are blocked here (requirement M2-FR8)."""
    cid = session.get("client_id")
    if not cid:
        return redirect(url_for("login"))
    row = query("SELECT account_status FROM client WHERE client_id = %s", (cid,), one=True)
    if row["account_status"] != "Active":
        flash("Your account is not active, so you cannot post projects.")
        return redirect(url_for("dashboard"))
    # Member 4's "Post a project" page in the combined app (application/integrated/run.py)
    return redirect(os.environ.get("MEMBER4_POST_PROJECT_URL", "/projects/projects/new"))


if __name__ == "__main__":
    app.run(debug=True, port=5002)  # distinct port per module so all can run together
