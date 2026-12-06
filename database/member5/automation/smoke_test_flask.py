#!/usr/bin/env python3
"""
smoke_test_flask.py - checks the Flask pages against a database (default: the LOCAL TEST database m5_verify_test
built by verify_member5.py). Uses the same DB_HOST / DB_PORT / DB_USER / DB_PASSWORD settings as the app.
It only reads pages and submits two forms that the database rejects, so nothing is saved.
Needs: pip install -r ../02_Flask_Application/Payment_Review_Flask_Module/requirements.txt
"""
import os, sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m5paths import APP_DIR, EVIDENCE_LOCAL
os.environ.setdefault("DB_NAME", "m5_verify_test")
sys.path.insert(0, str(APP_DIR))
import app as A
import mysql.connector


def first_id(sql):
    c = mysql.connector.connect(host=os.getenv("DB_HOST", "localhost"), port=int(os.getenv("DB_PORT", "3306")),
                                user=os.getenv("DB_USER", "root"), password=os.getenv("DB_PASSWORD", ""), database=os.environ["DB_NAME"])
    cur = c.cursor(); cur.execute(sql); r = cur.fetchone(); c.close()
    return str(r[0]) if r and r[0] is not None else None


def main():
    c = A.app.test_client()
    results = []

    def chk(tid, title, cond, note=""):
        results.append({"id": tid, "title": title, "passed": bool(cond), "observed": note})
        print(("PASS " if cond else "FAIL "), f"{tid:<12}{title:<62}{note}")

    for path in ["/", "/payments", "/payments/new", "/reviews", "/reviews/new", "/ratings"]:
        r = c.get(path)
        chk(f"PAGE{path}", f"Page {path} opens without a database error", r.status_code == 200 and b"Could not" not in r.data, f"HTTP {r.status_code}")

    r = c.get("/payments")
    chk("PAGE-FEE", "Payment history has the Platform fee column", b"platform fee" in r.data.lower())

    paid = first_id("SELECT MIN(assignment_id) FROM Project_Assignment WHERE payment_progress_status = 'Paid'")
    if paid is None:
        chk("APP-OVERPAY", "No fully paid assignment in this database, so the overpayment form check was skipped", False)
    else:
      r = c.post("/payments/new", data={"assignment_id": paid, "amount_paid": "1000", "payment_status": "Completed"}, follow_redirects=True)
      chk("APP-OVERPAY", f"App shows 'Overpayment rejected' (fully paid assignment {paid})", b"Overpayment rejected" in r.data)

    active = first_id("SELECT MIN(assignment_id) FROM Project_Assignment WHERE assignment_status = 'Active'")
    if active is None:
        chk("INT-09", "No Active assignment in this database, so the review form check was skipped", False)
    else:
      r = c.post("/reviews/new", data={"assignment_id": active, "rating": "4", "comment_text": "x"}, follow_redirects=True)
      chk("INT-09", f"App shows the database message 'Review rejected' (Active assignment {active})", b"Review rejected" in r.data)

    r = c.get("/api/fee?amount=1000")
    chk("INT-10", "Fee for 1000 comes from the database function", r.get_json() == {"fee": "100.00"}, str(r.get_json()))

    r = c.get("/ratings")
    chk("INT-11", "Rating page shows values from fn_freelancer_average_rating", b"/ 5" in r.data)

    c.post("/switch-role", data={"role": "Freelancer", "next": "/"})
    r = c.get("/payments/new", follow_redirects=True)
    chk("INT-08", "Freelancer role cannot record a payment (demo switch only)", b"Only a Client can record a payment" in r.data)

    ev = EVIDENCE_LOCAL; ev.mkdir(exist_ok=True)
    name = "flask_smoke.json" if os.environ["DB_NAME"] == "m5_verify_test" else f"flask_smoke_{os.environ['DB_NAME']}.json"
    (ev / name).write_text(json.dumps({"database": os.environ["DB_NAME"], "results": results}, indent=2), encoding="utf-8")
    ok = all(x["passed"] for x in results)
    print("\nRESULT:", "ALL APP CHECKS PASSED" if ok else "SOME APP CHECKS FAILED", f"({sum(x['passed'] for x in results)}/{len(results)}) on {os.environ['DB_NAME']}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
