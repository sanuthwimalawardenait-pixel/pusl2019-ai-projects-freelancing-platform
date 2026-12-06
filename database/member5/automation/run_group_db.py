#!/usr/bin/env python3
"""
run_group_db.py - runs the Member 5 integration files on the SHARED GROUP database, with safety checks.

Default (safe) mode - changes NO rows:
  1. Checks that Members 1-4 are loaded (Project_Assignment exists with the columns Member 5 needs).
  2. Takes a backup of Payment, Review and Project_Assignment with mysqldump (into the backups/ folder next to this script).
  3. Runs 01_Member_5_Schema.sql (tables, UDFs, triggers; it does not delete rows).
  4. Runs every test of 03_Member_5_Tests.sql. C tests are rejected by the database (nothing saved) and
     D tests use START TRANSACTION ... ROLLBACK. It checks that the row counts are the same afterwards.
  5. Saves the real output in evidence_group_db/ (results_group_db.json).

Sample-data mode (--run-sample-data) also runs 02_Member_5_Sample_Data.sql, which DELETES ALL Payment and
Review rows and resets payment_progress_status. It only runs when ALL of these are true:
  - you pass --group-agreed "<who agreed and when>", e.g. --group-agreed "Group chat 7 Dec, all 5 members"
  - the backup worked
  - you type the words  DELETE PAYMENT AND REVIEW  when asked
If fewer than 5 assignments are Completed it stops (you would get fewer than 10 reviews): ask Umal first.
It never changes Project_Assignment rows itself.

Examples (Windows + XAMPP)
  py run_group_db.py --mysql "C:\\xampp\\mysql\\bin\\mysql.exe" --user root
  py run_group_db.py --mysql "C:\\xampp\\mysql\\bin\\mysql.exe" --user root --run-sample-data --group-agreed "WhatsApp 7 Dec, all members"
"""
import json, re, shutil, subprocess, sys, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_member5 import (Runner, rows_of, err_line, retarget, run_tests, trigger_check, make_parser,
                            F01, F02, EXPECT, EXTRA, REAL_DB)

HERE = Path(__file__).resolve().parent
NEEDED_COLS = {"assignment_id", "freelancer_id", "agreed_amount", "assignment_status", "payment_progress_status"}
CONFIRM = "DELETE PAYMENT AND REVIEW"


def main():
    ap = make_parser(__doc__, REAL_DB)
    ap.add_argument("--run-sample-data", action="store_true", help="also run file 02 (DELETES all Payment and Review rows)")
    ap.add_argument("--group-agreed", default="", help="who agreed to running file 02, and when")
    ap.add_argument("--skip-backup", action="store_true", help="not recommended")
    a = ap.parse_args()
    R = Runner(a); db = a.db
    ev = HERE / "evidence_group_db"; shutil.rmtree(ev, ignore_errors=True); ev.mkdir()
    log = []

    def q(sql):
        rc, out, err = R.run(retarget(sql, db), db)
        if rc != 0:
            sys.exit(f"Database error: {err_line(err) or err.strip()}")
        return rows_of(out)

    print(f"GROUP database: {db}")
    # 1. prerequisites
    cols = {r[0] for r in q("SELECT COLUMN_NAME FROM information_schema.COLUMNS "
                            f"WHERE TABLE_SCHEMA = '{db}' AND TABLE_NAME = 'Project_Assignment';")[1:]}
    if not NEEDED_COLS <= cols:
        sys.exit("Project_Assignment is missing or has different columns. Load Members 1-3 and then Member 4 first.\n"
                 f"Missing: {sorted(NEEDED_COLS - cols)}")
    status = {r[0]: int(r[1]) for r in q("SELECT assignment_status, COUNT(*) FROM Project_Assignment GROUP BY assignment_status;")[1:]}
    completed = status.get("Completed", 0)
    print(f"  [ok] Project_Assignment found: {status}")
    log.append({"step": "prerequisites", "assignment_status_counts": status})

    # 2. backup
    if not a.skip_backup:
        dump = Path(a.mysql).with_name(Path(a.mysql).name.replace("mariadb", "mysqldump").replace("mysql", "mysqldump"))
        if not dump.exists():
            dump = shutil.which("mysqldump") or shutil.which("mariadb-dump")
        if not dump:
            sys.exit("mysqldump not found, so no backup can be made. Export the tables in phpMyAdmin, then use --skip-backup.")
        bdir = HERE / "backups"; bdir.mkdir(exist_ok=True)
        bfile = bdir / f"backup_{db}_{datetime.datetime.now():%Y%m%d_%H%M%S}.sql"
        tables = [t for t in ("Project_Assignment", "Payment", "Review")
                  if q(f"SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA='{db}' AND TABLE_NAME='{t}';")[1][0] != "0"]
        cmd = [str(dump), f"--user={a.user}", "--routines", "--triggers"] + ([f"--host={a.host}"] if a.host else []) \
              + ([f"--port={a.port}"] if a.port else []) + ([f"--password={a.password}"] if a.password else []) + [db] + tables
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        if p.returncode != 0:
            sys.exit("Backup failed: " + p.stderr.strip())
        bfile.write_text(p.stdout, encoding="utf-8")
        print(f"  [ok] backup saved: {bfile}")
        log.append({"step": "backup", "file": str(bfile)})

    # 3. schema
    rc, out, err = R.run(retarget(F01.read_text(encoding="utf-8"), db), db)
    (ev / "setup_01_schema.txt").write_text(out + err, encoding="utf-8")
    if rc != 0:
        sys.exit("01_Member_5_Schema.sql failed: " + (err_line(err) or err))
    print("  [ok] 01_Member_5_Schema.sql")

    # 3b. sample data, only with every safety condition
    if a.run_sample_data:
        if not a.group_agreed.strip():
            sys.exit("File 02 NOT run: pass --group-agreed \"<who agreed and when>\" after the group says yes.")
        if completed < 5:
            sys.exit(f"File 02 NOT run: only {completed} Completed assignments, so fewer than 10 reviews. "
                     "Ask Umal (Member 4) to complete more assignments with the group's agreement first.")
        print(f"\n  File 02 will DELETE ALL rows in Payment and Review in '{db}' and reset payment_progress_status.")
        if input(f"  Type {CONFIRM} to continue: ").strip() != CONFIRM:
            sys.exit("File 02 NOT run (confirmation not typed).")
        rc, out, err = R.run(retarget(F02.read_text(encoding="utf-8"), db), db)
        (ev / "setup_02_sample_data.txt").write_text(out + err, encoding="utf-8")
        if rc != 0:
            sys.exit("02_Member_5_Sample_Data.sql failed: " + (err_line(err) or err))
        print("  [ok] 02_Member_5_Sample_Data.sql:", rows_of(out)[1] if rows_of(out) else "")
        log.append({"step": "sample_data_02", "group_agreed": a.group_agreed})

    # 4. tests
    results = []
    def step(name, sql, dbn=None, must_ok=True):
        rc, out, err = R.run(sql, dbn)
        (ev / f"setup_{name}.txt").write_text(out + err, encoding="utf-8")
        return out, err
    before = q("SELECT (SELECT COUNT(*) FROM Payment), (SELECT COUNT(*) FROM Review);")[1]
    trigger_check(R, db, results, step)
    print("Running tests from 03_Member_5_Tests.sql on the group database")
    run_tests(R, db, ev, results)
    after = q("SELECT (SELECT COUNT(*) FROM Payment), (SELECT COUNT(*) FROM Review);")[1]
    same = before == after
    print(f"  {'PASS' if same else 'FAIL'}  tests left the data unchanged (Payment/Review rows {before} -> {after})")

    n = len(EXPECT) + len(EXTRA) + 1
    ok = all(r["passed"] for r in results) and same and len(results) == n
    server = rows_of(R.run("SELECT VERSION();")[1])[1][0]
    meta = {"run_at": datetime.datetime.now().isoformat(timespec="seconds"), "scope": "GROUP database",
            "server": server, "test_database": db, "all_passed": ok, "rows_unchanged_by_tests": same,
            "setup": log, "results": results}
    (ev / "results_group_db.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    failed = [r["id"] for r in results if not r["passed"]]
    print("\nRESULT (GROUP DATABASE):", "ALL TESTS PASSED" if ok else f"FAILED: {', '.join(failed)}", f"({n - len(failed)}/{n})")
    if "B5" in failed:
        print("  B5 needs 10+ payments, 10+ reviews and 1 refund. Agree with the group, then ask Umal about more Completed assignments.")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
