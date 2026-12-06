"""
app.py - Flask application for Member 3: AI Skills and Services Management.

Run on its own:  flask --app app run --debug --port 5003   ->  http://127.0.0.1:5003
In the combined group app, only these lines are needed:
    from m3_routes import m3
    import db as m3_db
    app.register_blueprint(m3)
    app.teardown_appcontext(m3_db.close_db)
"""

import os

from dotenv import load_dotenv

load_dotenv()  # read DB settings and DEMO_MODE from .env before anything else

from flask import Flask, redirect, url_for  # noqa: E402

import db  # noqa: E402
from m3_routes import m3  # noqa: E402

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-fallback-key")
app.register_blueprint(m3)
app.teardown_appcontext(db.close_db)


@app.route("/")
def home():
    # Temporary entry point until the group's combined home page exists.
    return redirect(url_for("m3.catalogue"))


if __name__ == "__main__":
    app.run(debug=True, port=5003)  # distinct port per module so all can run together
