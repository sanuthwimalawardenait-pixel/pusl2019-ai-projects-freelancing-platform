"""Smoke test for the combined app: every module's main pages load through one server.

Needs a database loaded from database/full_install.sql. Read-only: it signs in and opens
pages but submits no data-changing forms.
Run:  python check_integrated.py
"""
import re

import run

from werkzeug.test import Client  # noqa: E402

client = Client(run.application)
failures = []


def get(path, expect=200, contains=None):
    resp = client.get(path)
    body = resp.get_data(as_text=True)
    ok = resp.status_code == expect and (contains is None or contains in body)
    print(f"{'PASS' if ok else 'FAIL'}  GET {path} -> {resp.status_code}")
    if not ok:
        failures.append(path)
    return body


def csrf(body):
    match = re.search(r'name="csrf_token" value="([^"]+)"', body)
    return match.group(1) if match else ""


get("/", contains="Platform modules")

# Member 2: client sign-in (test account from database/member2/03_test_accounts.sql)
body = get("/clients/login")
assert 'action="/clients/login"' in body or "/clients/" in body, "Member 2 links were not prefixed"
resp = client.post("/clients/login", data={"email": "amara.perera@nexora-ai.example", "password": "Test@1234"})
print(f"{'PASS' if resp.status_code == 302 and '/clients/dashboard' in resp.headers['Location'] else 'FAIL'}  "
      f"POST /clients/login -> {resp.status_code} {resp.headers.get('Location')}")
get("/clients/dashboard")
get("/clients/profile")
get("/clients/organization")

# Member 3
get("/skills/", expect=302)
for page in ("/skills/catalogue/", "/skills/catalogue/search", "/skills/catalogue/my-skills", "/skills/catalogue/my-services"):
    get(page)

# Member 4: demo user switch
get("/projects/switch-user")
client.post("/projects/switch-user", data={"user_type": "client", "user_id": "1"})
get("/projects/projects/mine")
client.post("/projects/switch-user", data={"user_type": "freelancer", "user_id": "1"})
get("/projects/projects/browse")
get("/projects/assignments/mine")

# Member 5
body = get("/payments/")
assert 'href="/payments/payments"' in body, "Member 5 links were not prefixed"
get("/payments/payments")
get("/payments/reviews")
get("/payments/ratings")
get("/payments/payments/new", contains="fetch('/payments/api/fee")

# Member 6: admin sign-in (demo password is documented in database/member6/04_admin_sample_data.sql)
seed = open(run.APP_DIR.parent / "database/member6/04_admin_sample_data.sql").read()
password = re.search(r"Demo password for every sample admin account: (\S+)", seed).group(1)
body = get("/admin/login")
resp = client.post("/admin/login", data={"email": "sanuth.admin@aifreelance.lk", "password": password,
                                         "csrf_token": csrf(body)})
print(f"{'PASS' if resp.status_code == 302 else 'FAIL'}  POST /admin/login -> {resp.status_code}")
for page in ("/admin/", "/admin/accounts/freelancers", "/admin/projects", "/admin/payments", "/admin/reports"):
    get(page)

# Sessions are separate: still signed in to Member 2 after using the other modules.
get("/clients/dashboard")

print("\nAll pages loaded." if not failures else f"\n{len(failures)} failed: {failures}")
raise SystemExit(1 if failures else 0)
