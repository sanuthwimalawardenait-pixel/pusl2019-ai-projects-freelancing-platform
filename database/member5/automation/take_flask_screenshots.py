#!/usr/bin/env python3
"""
take_flask_screenshots.py - starts the Flask app, opens each page in a real Chrome/Chromium browser and saves the
six genuine page screenshots the checklist asks for (01-06) into the screenshots folder (04_Screenshots, or screenshots/member5 in the group repo).

The app reads the database named in DB_NAME (default here: m5_verify_test, the LOCAL TEST database built by
verify_member5.py). To photograph the app on the group database, set DB_NAME=ai_freelance_platform yourself.
The screenshots are real browser captures of the running app; nothing is drawn on top of them.

Needs: pip install playwright   then   python -m playwright install chromium
"""
import os, sys, threading, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m5paths import APP_DIR, SHOTS as OUT
os.environ.setdefault("DB_NAME", "m5_verify_test")
sys.path.insert(0, str(APP_DIR))

from werkzeug.serving import make_server
import app as A
from playwright.sync_api import sync_playwright

PORT = int(os.getenv("SHOT_PORT", "5055"))
BASE = f"http://127.0.0.1:{PORT}"

SHOTS = [
    ("01_Flask_Dashboard.png", "/", None),
    ("02_Record_Payment.png", "/payments/new", "fee"),
    ("03_Payment_History.png", "/payments", None),
    ("04_Submit_Review.png", "/reviews/new", None),
    ("05_Review_List.png", "/reviews", None),
    ("06_Rating_Summary.png", "/ratings", None),
]


def main():
    srv = make_server("127.0.0.1", PORT, A.app)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    OUT.mkdir(exist_ok=True)
    bad = []
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        for name, path, action in SHOTS:
            page.goto(BASE + path, wait_until="networkidle")
            if action == "fee":
                page.fill("#aid", "1")
                page.fill("#amt", "1000")
                page.wait_for_function("document.querySelector('#fee').textContent.includes('100.00')", timeout=5000)
            text = page.inner_text("body")
            if "Could not" in text or "Traceback" in text:
                bad.append(name)
            page.screenshot(path=str(OUT / name), full_page=True)
            print(("saved   " if name not in bad else "PROBLEM ") + name)
        browser.close()
    srv.shutdown()
    if bad:
        sys.exit("These pages showed a database error, check DB settings: " + ", ".join(bad))
    print(f"All 6 app screenshots saved (database: {os.environ['DB_NAME']}).")


if __name__ == "__main__":
    main()
