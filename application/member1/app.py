"""Member 1 - Freelancer Management (Flask + MySQL).

Pages, form fields, validation rules and styling come from Shenal's (Member 1) PHP
freelancer module, which ran on SQL Server. Member 6 (Sanuth) ported it to Flask and
MySQL on 8 Dec 2026 with AI assistance (Claude, Anthropic) so it runs on the group's
shared database. The behaviour is the same; the dashboard also shows the freelancer's
average client rating from Member 5's fn_freelancer_average_rating.
"""
import os
import secrets

import bcrypt
import mysql.connector
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or os.urandom(32)

AVAILABILITY = ("Available", "Busy", "Unavailable")


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "ai_freelance_platform"),
    )


def query_one(sql, params=()):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        return cur.fetchone()
    finally:
        conn.close()


def csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return session["csrf_token"]


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def check_csrf():
    if request.method == "POST":
        sent = request.form.get("csrf_token", "")
        if not secrets.compare_digest(sent, session.get("csrf_token", "")):
            abort(400, "The form expired. Please go back and try again.")


def logged_in_id():
    return session.get("freelancer_id")


@app.route("/")
def index():
    return redirect(url_for("dashboard" if logged_in_id() else "login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")
    f = request.form
    fname, lname = f.get("fname", "").strip(), f.get("lname", "").strip()
    email = f.get("email", "").strip().lower()
    password = f.get("password", "")
    phone, country = f.get("phone", "").strip(), f.get("country", "").strip()
    if (not fname or not lname or len(fname) > 50 or len(lname) > 50
            or "@" not in email or len(email) > 100
            or len(password) < 8 or len(phone) > 15 or len(country) > 50):
        flash("Please check your details. Password must contain at least 8 characters.", "error")
        return render_template("register.html"), 400

    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    conn = get_connection()
    try:
        cur = conn.cursor()
        # The account and its profile are created in one transaction, as in the PHP version.
        cur.execute(
            "INSERT INTO freelancer (first_name, last_name, email, password_hash, phone, country) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (fname, lname, email, password_hash, phone or None, country or None),
        )
        cur.execute(
            "INSERT INTO freelancer_profile (freelancer_id, headline, biography, years_experience, "
            "hourly_rate, availability_status) VALUES (%s, %s, %s, 0, 0, 'Available')",
            (cur.lastrowid, "New Freelancer", "Tell clients about your skills and experience."),
        )
        conn.commit()
    except mysql.connector.Error as e:
        conn.rollback()
        if e.errno == 1062:
            flash("Registration failed. This email may already be registered.", "error")
            return render_template("register.html"), 400
        if e.errno == 3819:  # CHECK failed, e.g. chk_freelancer_email on "a@b"
            flash("Please check your details. The email must look like name@example.com.", "error")
            return render_template("register.html"), 400
        raise
    finally:
        conn.close()
    flash("Your account has been created. Please log in.", "success")
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    account = query_one(
        "SELECT freelancer_id, password_hash, account_status FROM freelancer WHERE email = %s", (email,))
    # bcrypt reads the $2y$ hashes PHP's password_hash() wrote for the sample accounts.
    if not account or not bcrypt.checkpw(password.encode(), account["password_hash"].encode()):
        flash("Invalid email or password.", "error")
        return render_template("login.html"), 401
    if account["account_status"] != "Active":
        flash("Your account is not active. Please contact the platform administrator.", "error")
        return render_template("login.html"), 403
    session.clear()
    session["freelancer_id"] = account["freelancer_id"]
    return redirect(url_for("dashboard"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
def dashboard():
    fid = logged_in_id()
    if not fid:
        return redirect(url_for("login"))
    user = query_one(
        "SELECT f.first_name, f.last_name, f.email, f.account_status, fp.headline, "
        "fp.years_experience, fp.hourly_rate, fp.availability_status "
        "FROM freelancer f LEFT JOIN freelancer_profile fp ON fp.freelancer_id = f.freelancer_id "
        "WHERE f.freelancer_id = %s", (fid,))
    if not user:
        session.clear()
        return redirect(url_for("login"))
    total = query_one("SELECT COUNT(*) AS total_profiles FROM freelancer_profile")["total_profiles"]
    # Average client rating comes from Member 5's function over this freelancer's reviews.
    rating = query_one("SELECT fn_freelancer_average_rating(%s) AS rating", (fid,))["rating"]
    return render_template("dashboard.html", user=user, total_profiles=total, rating=rating)


@app.route("/profile", methods=["GET", "POST"])
def profile():
    fid = logged_in_id()
    if not fid:
        return redirect(url_for("login"))
    if request.method == "POST":
        f = request.form
        headline, biography = f.get("headline", "").strip(), f.get("biography", "").strip()
        portfolio, status = f.get("portfolio_details", "").strip(), f.get("status", "")
        try:
            experience, rate = int(f.get("experience", "")), float(f.get("rate", ""))
        except ValueError:
            experience = rate = -1
        if (not headline or len(headline) > 150 or len(biography) > 5000 or len(portfolio) > 5000
                or not 0 <= experience <= 60 or not 0 <= rate <= 99999999 or status not in AVAILABILITY):
            flash("Please check the form. Use valid experience, rate and availability values.", "error")
        else:
            conn = get_connection()
            try:
                conn.cursor().execute(
                    "UPDATE freelancer_profile SET headline = %s, biography = %s, years_experience = %s, "
                    "hourly_rate = %s, availability_status = %s, portfolio_details = %s WHERE freelancer_id = %s",
                    (headline, biography, experience, rate, status, portfolio, fid))
                conn.commit()
            finally:
                conn.close()
            flash("Your profile has been updated successfully.", "success")
        return redirect(url_for("profile"))
    data = query_one(
        "SELECT f.first_name, f.last_name, f.email, fp.headline, fp.biography, fp.years_experience, "
        "fp.hourly_rate, fp.portfolio_details, fp.availability_status "
        "FROM freelancer f LEFT JOIN freelancer_profile fp ON fp.freelancer_id = f.freelancer_id "
        "WHERE f.freelancer_id = %s", (fid,))
    if not data:
        abort(404, "Profile not found.")
    return render_template("profile.html", data=data, options=AVAILABILITY)


if __name__ == "__main__":
    app.run(debug=True, port=5001)  # distinct port per module so all can run together
