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


def post(path, data, location):
    resp = client.post(path, data=data)
    ok = resp.status_code == 302 and location in resp.headers.get("Location", "")
    print(f"{'PASS' if ok else 'FAIL'}  POST {path} -> {resp.status_code} {resp.headers.get('Location')}")
    if not ok:
        failures.append("POST " + path)


# Member 1: freelancer sign-in (demo password is documented in database/member1/01_freelancer_schema_and_data.sql)
seed = open(run.APP_DIR.parent / "database/member1/01_freelancer_schema_and_data.sql").read()
password = re.search(r"Demo password for these sample accounts: (\S+)", seed).group(1)
body = get("/freelancers/login", contains='action="/freelancers/login"')
post("/freelancers/login", {"email": "john@gmail.com", "password": password, "csrf_token": csrf(body)}, "/freelancers/dashboard")
get("/freelancers/dashboard", contains="Average client rating")
get("/freelancers/profile", contains="Build your freelancer profile")

# Member 2: client sign-in (test account from database/member2/03_test_accounts.sql)
body = get("/clients/login")
assert 'href="/clients/register"' in body, "Member 2 links do not include /clients/"
post("/clients/login", {"email": "amara.perera@nexora-ai.example", "password": "Test@1234"}, "/clients/dashboard")
get("/clients/dashboard", contains='href="/clients/post-project"')
resp = client.get("/clients/post-project")
print(f"{'PASS' if resp.headers.get('Location') == '/projects/projects/new' else 'FAIL'}  GET /clients/post-project -> {resp.headers.get('Location')}")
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

# Sessions are separate: still signed in to Members 1 and 2 after using the other modules.
get("/clients/dashboard")
get("/freelancers/dashboard", contains="Average client rating")

print("\nAll pages loaded." if not failures else f"\n{len(failures)} failed: {failures}")
raise SystemExit(1 if failures else 0)
