#!/usr/bin/env python3
"""
run_shared_db.py - the whole Member 5 shared-database run in ONE command, as the group leader asked:

  1. Rebuilds ai_freelance_platform from the group repository's database/full_install.sql
     (it first DROPS the database ai_freelance_platform on THIS MySQL/MariaDB server - your own XAMPP copy).
  2. Makes sure Umal's database/member4/07_review_test_data.sql has run (full_install.sql includes it since
     7 Dec 2026; for an older full_install.sql it is run separately) -> 5 Completed assignments, 10 reviews.
  3. Runs Member 5's 01_Member_5_Schema.sql and 02_Member_5_Sample_Data.sql, then every test of
     03_Member_5_Tests.sql (run_group_db.py: backup first, every test rolled back, row counts checked).
  4. Checks the Flask app on the same database (smoke_test_flask.py).
  5. Takes the genuine screenshots: Flask pages and phpMyAdmin (take_flask_screenshots.py, take_phpmyadmin_screenshots.py).
  6. Writes the shared-database results into the Word reports (update_reports.py).

Run it from the group repository (database/member5/automation), or pass --repo to point at a clone of it.

Example (Windows + XAMPP, Apache and MySQL started)
  py run_shared_db.py --mysql "C:\\xampp\\mysql\\bin\\mysql.exe" --user root
"""
import os, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from m5paths import REPO_DATABASE
from verify_member5 import Runner, err_line, make_parser

CONFIRM = "REBUILD"


def run(cmd, env=None, stdin=None):
    print("\n>>", " ".join(str(c) for c in cmd[1:]))
    p = subprocess.run([sys.executable] + cmd, cwd=HERE, env=env, input=stdin, text=True)
    if p.returncode != 0:
        sys.exit(f"Stopped: {cmd[0]} failed (see above).")


def main():
    ap = make_parser(__doc__, "ai_freelance_platform")
    ap.add_argument("--repo", help="path to the group repository clone (not needed when run from inside it)")
    ap.add_argument("--pma-url", default="http://localhost/phpmyadmin")
    ap.add_argument("--pma-user"); ap.add_argument("--pma-password", default="")
    ap.add_argument("--yes", action="store_true", help="do not ask before rebuilding (only for your own local copy)")
    a = ap.parse_args()

    database = Path(a.repo).resolve() / "database" if a.repo else REPO_DATABASE
    if not database or not (database / "full_install.sql").exists():
        sys.exit("database/full_install.sql not found. Run from the group repository or pass --repo <path to the clone>.")
    extra = database / "member4" / "07_review_test_data.sql"
    if not extra.exists():
        sys.exit("database/member4/07_review_test_data.sql (Umal) not found. Pull the latest repository first.")
    if a.db != "ai_freelance_platform":
        sys.exit("full_install.sql always builds ai_freelance_platform; keep --db ai_freelance_platform.")

    print(f"This DROPS and rebuilds the database '{a.db}' on this server from {database / 'full_install.sql'}.")
    print("Use it on your own local copy (XAMPP), not on a server other people are using.")
    if not a.yes and input(f"Type {CONFIRM} to continue: ").strip() != CONFIRM:
        sys.exit("Nothing changed.")

    R = Runner(a)
    rc, out, err = R.run(f"DROP DATABASE IF EXISTS `{a.db}`;")
    if rc: sys.exit("Could not drop the database: " + (err_line(err) or err))
    full = database / "full_install.sql"
    steps = [full]
    if "SOURCE: database/member4/07_review_test_data.sql" not in full.read_text(encoding="utf-8"):
        steps.append(extra)            # older full_install.sql without Umal's 07 file
    for f in steps:
        rc, out, err = R.run(f.read_text(encoding="utf-8"))
        if rc: sys.exit(f"{f.name} failed: " + (err_line(err) or err))
        print(f"[ok] {f.relative_to(database.parent)}")

    login = ["--mysql", a.mysql, "--user", a.user, "--password", a.password, "--db", a.db] + \
            (["--host", a.host] if a.host else []) + (["--port", a.port] if a.port else [])
    run(["run_group_db.py"] + login + ["--run-sample-data", "--group-agreed",
         "Group leader: sample data file fine on a fresh install; Umal (Member 4) added and agreed 07_review_test_data.sql"],
        stdin="DELETE PAYMENT AND REVIEW\n")

    env = dict(os.environ, DB_NAME=a.db, DB_USER=a.user, DB_PASSWORD=a.password,
               DB_HOST=a.host or os.environ.get("DB_HOST", "localhost"), DB_PORT=a.port or os.environ.get("DB_PORT", "3306"))
    run(["smoke_test_flask.py"], env=env)
    run(["take_flask_screenshots.py"], env=env)
    pma = ["--url", a.pma_url, "--db", a.db] + (["--pma-user", a.pma_user, "--pma-password", a.pma_password] if a.pma_user else [])
    run(["take_phpmyadmin_screenshots.py"] + pma)
    run(["update_reports.py"])
    print("\nALL DONE on the shared database: tests, app checks, screenshots and reports are updated.")


if __name__ == "__main__":
    main()
