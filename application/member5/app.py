import os
from decimal import Decimal, InvalidOperation
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error

app=Flask(__name__)
app.secret_key=os.getenv("SECRET_KEY","dev-key-change-me")

def db():
    return mysql.connector.connect(host=os.getenv("DB_HOST","localhost"),
        port=int(os.getenv("DB_PORT","3306")), user=os.getenv("DB_USER","root"),
        password=os.getenv("DB_PASSWORD",""), database=os.getenv("DB_NAME","ai_freelance_platform"))

@app.route("/")
def home(): return render_template("home.html")

@app.route("/payments/new",methods=["GET","POST"])
def new_payment():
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
        except Error as e: flash(f"Database error: {e}. Check XAMPP MySQL and your table.","error")
    return render_template("payment_form.html",today=str(date.today()))

@app.route("/payments")
def payment_history():
    try:
        conn=db(); cur=conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM Payment ORDER BY payment_id DESC"); rows=cur.fetchall()
        cur.close(); conn.close()
    except Error as e: flash(f"Could not load payments: {e}","error"); rows=[]
    return render_template("payment_history.html",payments=rows)

@app.route("/reviews/new",methods=["GET","POST"])
def new_review():
    if request.method=="POST":
        try:
            aid=int(request.form["assignment_id"]); rating=int(request.form["rating"]); typ=request.form["reviewer_type"]
            if aid<=0: raise ValueError("Assignment ID must be positive.")
            if rating not in range(1,6): raise ValueError("Rating must be from 1 to 5.")
            if typ not in ("Client","Freelancer"): raise ValueError("Select Client or Freelancer.")
            conn=db(); cur=conn.cursor()
            cur.execute("INSERT INTO Review (assignment_id,reviewer_type,rating,comment_text,review_date) VALUES (%s,%s,%s,%s,%s)",
                (aid,typ,rating,request.form.get("comment_text","").strip() or None,str(date.today())))
            conn.commit(); cur.close(); conn.close()
            flash("Review submitted.","success"); return redirect(url_for("review_list"))
        except ValueError as e: flash(str(e),"error")
        except Error as e:
            msg="This reviewer type already submitted a review for this assignment." if "Duplicate entry" in str(e) else str(e)
            flash(f"Could not save review: {msg}","error")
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
        cur.execute("SELECT assignment_id,ROUND(AVG(rating),2) average_rating,COUNT(*) review_count FROM Review WHERE reviewer_type='Client' GROUP BY assignment_id ORDER BY assignment_id")
        rows=cur.fetchall(); cur.close(); conn.close()
    except Error as e: flash(f"Could not calculate ratings: {e}","error"); rows=[]
    return render_template("ratings.html",ratings=rows)

@app.template_filter("money")
def money(v): return f"{Decimal(str(v)):.2f}"

if __name__=="__main__": app.run(debug=True)
