import os
from decimal import Decimal, InvalidOperation
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from mysql.connector import Error

app=Flask(__name__)
app.secret_key=os.getenv("SECRET_KEY","dev-key-change-me")

ROLES=("Client","Freelancer")

# LOGIN (agreed with the group leader until the group has a real login):
# the module reads session["role"] and session["user_id"]. When the group login is added, it only has to
# set these two keys after a real sign-in. Until then the "Demo role" switch in the top bar sets them.
def current_role():
    return session.get("role","Client")

def current_user_id():
    return session.get("user_id")

@app.context_processor
def inject_role():
    return {"role":current_role(),"user_id":current_user_id(),"roles":ROLES}

@app.route("/switch-role",methods=["POST"])
def switch_role():
    # DEMO ONLY: not a real login. It sets the same session keys the real login will set.
    r=request.form.get("role")
    if r in ROLES: session["role"]=r
    uid=(request.form.get("user_id") or "").strip()
    if uid.isdigit() and int(uid)>0: session["user_id"]=int(uid)
    elif uid=="": session.pop("user_id",None)
    nxt=request.form.get("next") or url_for("home")
    if not nxt.startswith("/") or nxt.startswith("//"): nxt=url_for("home")
    return redirect(nxt)

def friendly(e):
    # 1644 = message raised by our SIGNAL triggers; 1452 = foreign key (assignment does not exist)
    if getattr(e,"errno",None)==1644: return e.msg
    if getattr(e,"errno",None)==1452: return "That assignment ID does not exist."
    if "Duplicate entry" in str(e): return "This reviewer type already submitted a review for this assignment."
    return str(e)

def db():
    return mysql.connector.connect(host=os.getenv("DB_HOST","localhost"),
        port=int(os.getenv("DB_PORT","3306")), user=os.getenv("DB_USER","root"),
        password=os.getenv("DB_PASSWORD",""), database=os.getenv("DB_NAME","ai_freelance_platform"))

@app.route("/")
def home(): return render_template("home.html")

@app.route("/payments/new",methods=["GET","POST"])
def new_payment():
    if current_role()!="Client":
        flash("Only a Client can record a payment (demo role switch).","error")
        return redirect(url_for("payment_history"))
    if request.method=="POST":
        try:
            aid=int(request.form["assignment_id"]); amount=Decimal(request.form["amount_paid"])
            status=request.form["payment_status"]
            if aid<=0 or amount<=0: raise ValueError("Assignment ID and amount must be greater than zero.")
            if status not in ("Pending","Completed","Failed","Refunded"): raise ValueError("Invalid payment status.")
            conn=db(); cur=conn.cursor()
            cur.execute("INSERT INTO Payment (assignment_id,amount_paid,payment_date,payment_status,payment_method,reference_no) VALUES (%s,%s,%s,%s,%s,%s)",
                (aid,str(amount),request.form.get("payment_date") or str(date.today()),status,request.form.get("payment_method") or None,request.form.get("reference_no") or None))
            conn.commit(); cur.close(); conn.close()
            flash("Payment record saved.","success"); return redirect(url_for("payment_history"))
        except (ValueError,InvalidOperation) as e: flash(str(e),"error")
        except Error as e: flash(f"Payment not saved: {friendly(e)}","error")
    return render_template("payment_form.html",today=str(date.today()))

@app.route("/api/fee")
def api_fee():
    # The platform fee is calculated by the database function fn_calculate_platform_fee.
    try:
        amount=Decimal(request.args.get("amount","0") or "0")
        if amount<0: raise ValueError("Amount cannot be negative")
        conn=db(); cur=conn.cursor()
        cur.execute("SELECT fn_calculate_platform_fee(%s)",(str(amount),))
        fee=cur.fetchone()[0]; cur.close(); conn.close()
        return {"fee":f"{Decimal(str(fee)):.2f}"}
    except (ValueError,InvalidOperation) as e: return {"error":str(e)},400
    except Error as e: return {"error":friendly(e)},400

@app.route("/payments")
def payment_history():
    try:
        conn=db(); cur=conn.cursor(dictionary=True)
        cur.execute("SELECT p.*,fn_calculate_platform_fee(p.amount_paid) AS platform_fee FROM Payment p ORDER BY p.payment_id DESC"); rows=cur.fetchall()
        cur.close(); conn.close()
    except Error as e: flash(f"Could not load payments: {e}","error"); rows=[]
    return render_template("payment_history.html",payments=rows)

@app.route("/reviews/new",methods=["GET","POST"])
def new_review():
    if request.method=="POST":
        try:
            aid=int(request.form["assignment_id"]); rating=int(request.form["rating"]); typ=current_role()
            if aid<=0: raise ValueError("Assignment ID must be positive.")
            if rating not in range(1,6): raise ValueError("Rating must be from 1 to 5.")
            if typ not in ("Client","Freelancer"): raise ValueError("Select Client or Freelancer.")
            conn=db(); cur=conn.cursor()
            cur.execute("INSERT INTO Review (assignment_id,reviewer_type,rating,comment_text,review_date) VALUES (%s,%s,%s,%s,%s)",
                (aid,typ,rating,request.form.get("comment_text","").strip() or None,str(date.today())))
            conn.commit(); cur.close(); conn.close()
            flash("Review submitted.","success"); return redirect(url_for("review_list"))
        except ValueError as e: flash(str(e),"error")
        except Error as e: flash(f"Could not save review: {friendly(e)}","error")
    return render_template("review_form.html")

@app.route("/reviews")
def review_list():
    try:
        conn=db(); cur=conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM Review ORDER BY review_id DESC"); rows=cur.fetchall()
        cur.close(); conn.close()
    except Error as e: flash(f"Could not load reviews: {e}","error"); rows=[]
    return render_template("review_list.html",reviews=rows)

@app.route("/ratings")
def ratings():
    try:
        conn=db(); cur=conn.cursor(dictionary=True)
        cur.execute("""
            SELECT pa.freelancer_id,
                   fn_freelancer_average_rating(pa.freelancer_id) AS average_rating,
                   COUNT(r.review_id) AS review_count
            FROM Project_Assignment pa
            LEFT JOIN Review r
              ON r.assignment_id = pa.assignment_id
             AND r.reviewer_type = 'Client'
            GROUP BY pa.freelancer_id
            ORDER BY pa.freelancer_id
        """)
        rows=cur.fetchall(); cur.close(); conn.close()
    except Error as e: flash(f"Could not calculate ratings: {e}","error"); rows=[]
    return render_template("ratings.html",ratings=rows)

@app.template_filter("money")
def money(v): return f"{Decimal(str(v)):.2f}"

if __name__=="__main__": app.run(debug=True, port=5005)  # distinct port per module so all can run together
