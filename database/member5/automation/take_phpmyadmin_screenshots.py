#!/usr/bin/env python3
"""
take_phpmyadmin_screenshots.py - opens phpMyAdmin in a real browser, runs the SAME SQL as file 03 for each
checklist item (07-21) in the SQL tab, and saves a genuine phpMyAdmin screenshot of the result.

Works with XAMPP's phpMyAdmin (default http://localhost/phpmyadmin, user root, no password - XAMPP logs in
automatically). If your phpMyAdmin shows a login page, pass --pma-user and --pma-password.

SAFE ON THE GROUP DATABASE: it never runs file 02. Item 15 runs only the final-check SELECT of file 02.
Tests C* fail on purpose and are wrapped in START TRANSACTION ... ROLLBACK, like test D1b,
so nothing is saved even if the data is not what a test expects.

Examples
  python take_phpmyadmin_screenshots.py --db m5_verify_test                       (local test database)
  python take_phpmyadmin_screenshots.py --db ai_freelance_platform --out-subfolder group_db   (group database)

Needs: pip install playwright   then   python -m playwright install chromium
"""
import argparse, sys, re
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_member5 import parse_blocks, retarget, F02, F03, TRIGGER_SQL

from m5paths import SHOTS


def final_check_sql():
    text = F02.read_text(encoding="utf-8")
    start = text.index("-- Final check:")
    end = text.index("-- END OF FILE 02")
    return "\n".join(l for l in text[start:end].splitlines() if not l.startswith("--")).strip()


def items(db):
    t = {bid: retarget(sql, db).strip() for bid, kind, sql in parse_blocks(F03.read_text(encoding="utf-8"))}
    return [
        ("07_Payment_Table_Structure.png", "structure", "Payment"),
        ("08_Review_Table_Structure.png", "structure", "Review"),
        ("09_Foreign_Keys.png", "sql", t["B4"]),
        ("10_Payment_Status.png", "sql", t["B1"]),
        ("11_Triggers.png", "sql", retarget(TRIGGER_SQL, db)),
        ("12_Platform_Fee_UDF.png", "sql", t["B2"]),
        ("13_Freelancer_Rating_UDF.png", "sql", t["B3"]),
        ("13b_Freelancer_Rating_UDF_Unknown.png", "sql", t["B3b"]),
        ("14_Data_Checks_Zero_Rows.png", "sql", t["A1"]),
        ("14b_Data_Checks_Zero_Rows_Reviews.png", "sql", t["A2"]),
        ("15_Sample_Data_Check.png", "sql", final_check_sql()),
        ("16_Overpayment_Rejected.png", "sql", t["C1"]),
        ("17_Review_Active_Rejected.png", "sql", t["C2"]),
        ("17b_Review_Cancelled_Rejected.png", "sql", t["C3"]),
        ("18_Invalid_Rating.png", "sql", t["C6"]),
        ("19_Invalid_Payment_Amount.png", "sql", t["C7"]),
        ("20_Row_Counts.png", "sql", t["B5"]),
        ("21_Payment_Delete_Status_Recalculation.png", "sql", t["D1b"]),
        ("17c_Review_Unknown_Assignment.png", "sql", t["C4"]),
        ("23_Presentation_Demo.png", "sql", demo_sql(db)),
    ]


def demo_sql(db):
    """File 04 (presentation demo) without its USE line; it ends with ROLLBACK, so nothing is saved."""
    f = F03.with_name("04_Member_5_Presentation_Demo.sql")
    lines = [l for l in f.read_text(encoding="utf-8").splitlines() if not l.startswith(("USE ", "--"))]
    return retarget("\n".join(lines).strip(), db)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default="http://localhost/phpmyadmin")
    ap.add_argument("--db", default="m5_verify_test")
    ap.add_argument("--pma-user"); ap.add_argument("--pma-password", default="")
    ap.add_argument("--out-subfolder", default="", help="save into a subfolder of the screenshots folder")
    a = ap.parse_args()
    out = SHOTS / a.out_subfolder
    out.mkdir(parents=True, exist_ok=True)
    base = a.url.rstrip("/")
    problems = []

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1366, "height": 900})
        page.goto(base + "/index.php")
        if page.locator("#input_username").count() and a.pma_user:
            page.fill("#input_username", a.pma_user)
            page.fill("#input_password", a.pma_password)
            page.click("#input_go")
            page.wait_for_load_state("networkidle")
        if page.locator("#input_username").count():
            sys.exit("phpMyAdmin is asking for a login. Run again with --pma-user and --pma-password.")

        for name, kind, what in items(a.db):
            if name.startswith(("16_", "17", "18_", "19_")):
                # expected to be rejected; the transaction makes sure nothing is kept if a row were ever accepted
                what = "START TRANSACTION;\n" + what + "\nROLLBACK;"
            if kind == "structure":
                page.goto(f"{base}/index.php?route=/table/structure&db={a.db}&table={what}", wait_until="networkidle")
            else:
                page.goto(f"{base}/index.php?route=/database/sql&db={a.db}", wait_until="networkidle")
                page.wait_for_selector("#button_submit_query")
                page.evaluate("""(q) => {
                    const ta = document.getElementById('sqlquery');
                    const cm = ta.parentElement.querySelector('.CodeMirror');
                    if (cm && cm.CodeMirror) cm.CodeMirror.setValue(q); else ta.value = q;
                }""", what)
                page.click("#button_submit_query")
                page.wait_for_selector(".result_query, .alert-danger, .error, #page_content .alert", timeout=15000)
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(400)
            area = page.locator("#page_content")
            target = area if area.count() else page
            target.screenshot(path=str(out / name))
            txt = page.inner_text("#page_content") if area.count() else ""
            expect_error = name.startswith(("16_", "17", "18_", "19_"))
            expect_empty = name.startswith("14")
            has_error = bool(re.search(r"#\d{4}|MySQL said", txt))
            is_empty = "empty result set" in txt and "Showing rows" not in txt
            if kind == "sql" and (expect_error != has_error or (not expect_error and expect_empty != is_empty)):
                problems.append(name)
            print(("saved   " if name not in problems else "CHECK   ") + name)
        browser.close()

    if problems:
        print("Look at these screenshots, the result was not what the test expects: " + ", ".join(problems))
        sys.exit(1)
    print(f"All phpMyAdmin screenshots saved to {out} (database: {a.db}).")


if __name__ == "__main__":
    main()
