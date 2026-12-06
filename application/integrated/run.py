"""Combined group application: one server, one home page, every member's module.

Integration by Member 6 (Sanuth). Drafted with AI assistance (Claude, Anthropic, 7 Dec 2026);
reviewed and tested by Member 6. Each member's own app is loaded unchanged from
application/memberN/app.py and mounted under its own path; their code stays theirs.

Run:  python run.py        ->  http://127.0.0.1:5000
"""
import importlib.util
import os
import re
import sys
from pathlib import Path

from flask import Flask, render_template
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from werkzeug.serving import run_simple

APP_DIR = Path(__file__).resolve().parent.parent

# (mount path, member folder, module title, owner, how users get in)
MODULES = [
    ("/clients", "member2", "Client Management", "Member 2", "Client sign-in and registration"),
    ("/skills", "member3", "AI Skills and Services", "Member 3", "Catalogue, freelancer skills and services"),
    ("/projects", "member4", "Projects and Proposals", "Member 4", "Demo user switch (pick a client or freelancer)"),
    ("/payments", "member5", "Payments and Reviews", "Member 5", "Demo role switch (Client or Freelancer)"),
    ("/admin", "member6", "Administration and Reporting", "Member 6", "Administrator sign-in"),
]
# Module names that more than one member uses for their own helper files.
LOCAL_MODULES = {"app", "db", "helpers", "m3_routes", "catalogue_model"}


def load_member_app(folder):
    """Import application/<folder>/app.py with its own folder first on the path."""
    path = APP_DIR / folder
    for name in LOCAL_MODULES:
        sys.modules.pop(name, None)  # so member3's db.py is not reused for member4
    sys.path.insert(0, str(path))
    try:
        spec = importlib.util.spec_from_file_location(f"{folder}_app", path / "app.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module  # Flask finds templates/ and static/ through this entry
        spec.loader.exec_module(module)
    finally:
        sys.path.remove(str(path))
    member_app = module.app
    # One browser talks to five apps: give each its own session cookie so signing in
    # to one module does not overwrite another module's session.
    member_app.config["SESSION_COOKIE_NAME"] = f"session_{folder}"
    return member_app


class PrefixLinks:
    """Add the mount path to links a member wrote as "/page" instead of url_for().

    shortcut: rewrites href/action/src, fetch() paths and redirect targets in the HTML text;
    remove once members 2 and 5 build their links with url_for().
    """

    def __init__(self, app, prefix):
        self.app, self.prefix = app, prefix
        # links in HTML attributes and in fetch('/...') calls inside page scripts
        self.pattern = re.compile(rf"""((?:href|action|src)="|fetch\(')/(?!{re.escape(prefix[1:])}/|/)""".encode())

    def __call__(self, environ, start_response):
        captured = {}

        def capture(status, headers, exc_info=None):
            captured["status"], captured["headers"] = status, headers
            return lambda data: None

        result = self.app(environ, capture)
        try:
            body = b"".join(result)
        finally:
            if hasattr(result, "close"):
                result.close()
        headers = []
        for key, value in captured["headers"]:
            if key.lower() == "location" and value.startswith("/") and not value.startswith(self.prefix + "/"):
                value = self.prefix + value
            if key.lower() != "content-length":
                headers.append((key, value))
        if any(k.lower() == "content-type" and v.startswith("text/html") for k, v in headers):
            body = self.pattern.sub(rb"\1" + self.prefix.encode() + b"/", body)
        headers.append(("Content-Length", str(len(body))))
        start_response(captured["status"], headers)
        return [body]


home = Flask(__name__)


@home.get("/")
def index():
    return render_template("index.html", modules=MODULES)


def build():
    mounts = {}
    for prefix, folder, *_ in MODULES:
        member_app = load_member_app(folder)
        needs_rewrite = folder in ("member2", "member5")  # they use hard-coded "/page" links
        mounts[prefix] = PrefixLinks(member_app, prefix) if needs_rewrite else member_app
    return DispatcherMiddleware(home, mounts)


application = build()

if __name__ == "__main__":
    run_simple("127.0.0.1", int(os.getenv("PORT", "5000")), application, use_reloader=False)
