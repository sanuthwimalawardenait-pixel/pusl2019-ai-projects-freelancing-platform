#!/usr/bin/env python3
"""
verify_member5.py - runs the whole Member 5 SQL check in ONE command, on a SEPARATE LOCAL TEST database.

What it does (in order):
  1. Creates a fresh local test database (default name: m5_verify_test). It never touches ai_freelance_platform.
  2. Runs the mock Project_Assignment (+ 3 test-only Completed assignments), then 01 schema (twice, to prove
     it is safe to re-run), then 02 sample data, then every test in 03 (A, B, C and D blocks) and extra checks.
  3. Checks each result against the expected result and writes the REAL output to evidence/.
  4. Prints a PASS / FAIL table. Exit code is 0 only if everything passed.

All results are LOCAL TEST results (mock Project_Assignment). For the shared group database use run_group_db.py.

Needs only Python 3 and the mysql/mariadb command line client (XAMPP: C:\\xampp\\mysql\\bin\\mysql.exe).

Examples
  python verify_member5.py --mysql "C:\\xampp\\mysql\\bin\\mysql.exe" --user root
  python verify_member5.py --user root --password secret --host 127.0.0.1
"""
import argparse, json, re, subprocess, sys, datetime, shutil
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m5paths import ROOT, INTEGRATION, TEST_ONLY, EVIDENCE_LOCAL
MOCK0 = TEST_ONLY / "00_Mock_Project_Assignment_TESTING_ONLY.sql"
MOCK1 = TEST_ONLY / "01_Mock_Extra_Completed_Assignments_TESTING_ONLY.sql"
F01 = INTEGRATION / "01_Member_5_Schema.sql"
F02 = INTEGRATION / "02_Member_5_Sample_Data.sql"
F03 = INTEGRATION / "03_Member_5_Tests.sql"
REAL_DB = "ai_freelance_platform"


# ---------------------------------------------------------------- running SQL
class Runner:
    def __init__(self, a):
        self.cmd = [a.mysql, "--table", "--default-character-set=utf8mb4", f"--user={a.user}"]
        if a.host: self.cmd.append(f"--host={a.host}")
        if a.port: self.cmd.append(f"--port={a.port}")
        if a.password: self.cmd.append(f"--password={a.password}")

    def run(self, sql, db=None):
        cmd = list(self.cmd) + ([f"--database={db}"] if db else [])
        p = subprocess.run(cmd, input=sql, capture_output=True, text=True, encoding="utf-8")
        return p.returncode, p.stdout, p.stderr


def retarget(sql, db):
    """Point a script at the given database instead of ai_freelance_platform."""
    return sql.replace(REAL_DB, db)


# ---------------------------------------------------------------- reading 03 tests
def parse_blocks(text):
    """Return list of (id, kind, sql). kind = 'active' for sections A/B, 'commented' for [TEST ..] blocks."""
    lines = text.splitlines()
    blocks, i = [], 0
    while i < len(lines):
        ln = lines[i]
        m_ab = re.match(r"^-- ([AB]\d+b?)\. ", ln)
        m_t = re.match(r"^-- \[TEST (\w+)\]", ln)
        if m_ab or m_t:
            bid = (m_ab or m_t).group(1)
            body, j = [], i + 1
            while (j < len(lines) and lines[j].strip() != "" and not lines[j].startswith("-- ---")
                   and not lines[j].startswith("-- END OF FILE")):
                body.append(lines[j]); j += 1
            if m_ab:
                blocks.append((bid, "active", "\n".join(l for l in body if not l.startswith("--"))))
            else:
                blocks.append((bid, "commented", "\n".join(re.sub(r"^-- ?", "", l) for l in body)))
            i = j
        else:
            i += 1
    return blocks


# ---------------------------------------------------------------- expected results
def err_line(err):
    for l in err.splitlines():
        if l.startswith("ERROR"):
            return l.strip()
    return ""

def rows_of(out):
    """Rows of a mysql --table result as lists of cells (first row is the header)."""
    return [[c.strip() for c in l.strip("|").split("|")] for l in out.splitlines() if l.startswith("|")]

def expect_error(text):
    def f(rc, out, err):
        e = err_line(err)
        return (rc != 0 and text.lower() in e.lower()), (e or "NO ERROR (the statement was accepted)")
    return f

def check_A(rc, out, err):
    r = rows_of(out)
    return (rc == 0 and len(r) == 0), ("0 rows returned" if len(r) == 0 else f"{len(r)-1} unexpected row(s)")

def check_B1(rc, out, err):
    r = rows_of(out)[1:]
    bad = []
    for sid, st, agreed, paid, prog in r:
        if (st, prog) not in (("Completed", "Paid"), ("Active", "Partially Paid"), ("Cancelled", "Unpaid")):
            bad.append(sid)
    ok = rc == 0 and r and not bad
    return ok, (f"{len(r)} assignments checked; Completed=Paid, Active=Partially Paid, Cancelled=Unpaid"
                if ok else f"wrong status for assignment(s) {bad}")

def check_B2(rc, out, err):
    r = rows_of(out)[1:]
    ok = rc == 0 and r and r[0][1] == "100.00" and r[0][2] == "900.00"
    return ok, (f"platform_fee {r[0][1]}, freelancer_receives {r[0][2]}" if r else "no row")

def check_B3(rc, out, err):
    r = rows_of(out)[1:]
    ok = rc == 0 and r and r[0][1] == r[0][2] and r[0][1] not in ("", "NULL")
    return ok, (f"freelancer {r[0][0]}: udf_result {r[0][1]} = plain_average {r[0][2]}" if r else "no row")

def check_B3b(rc, out, err):
    r = rows_of(out)[1:]
    return (rc == 0 and r and r[0][0] == "0.00"), (f"unknown freelancer rating = {r[0][0]}" if r else "no row")

def check_B4(rc, out, err):
    names = sorted(c[1] for c in rows_of(out)[1:])
    return (rc == 0 and names == ["fk_payment_assignment", "fk_review_assignment"]), f"{len(names)} rows: {', '.join(names)}"

def check_B5(rc, out, err):
    p, v, f = (int(x) for x in rows_of(out)[1])
    return (rc == 0 and p >= 10 and v >= 10 and f >= 1), f"payment_rows {p}, review_rows {v}, refunded_rows {f}"

def check_D1(rc, out, err):
    r = rows_of(out)[1:]
    return (rc == 0 and r and r[0][1] == "Partially Paid"), (f"accepted; status {r[0][1]}; rolled back" if r else err_line(err) or "no row")

def check_D1b(rc, out, err):
    vals = [c[1] for c in rows_of(out) if len(c) == 2 and c[1] in ("Paid", "Partially Paid", "Unpaid")]
    ok = rc == 0 and vals == ["Paid", "Partially Paid"]
    return ok, (f"before delete: {vals[0]}, after delete: {vals[1]}; rolled back" if len(vals) == 2 else "unexpected output")

def check_D3(rc, out, err):
    r = rows_of(out)[1:]
    types = sorted(c[2] for c in r)
    return (rc == 0 and types == ["Client", "Freelancer"]), (f"accepted: review rows {', '.join(types)}; rolled back" if r else err_line(err))

EXPECT = {
    "A1": check_A, "A2": check_A, "B1": check_B1, "B2": check_B2, "B3": check_B3, "B3b": check_B3b,
    "B4": check_B4, "B5": check_B5,
    "C1": expect_error("Overpayment rejected"),
    "C2": expect_error("Review rejected"), "C3": expect_error("Review rejected"), "C4": expect_error("assignment not found"),
    "C5": expect_error("Duplicate entry"),
    "C6": expect_error("chk_review_rating"), "C7": expect_error("chk_payment_amount"),
    "C8": expect_error("chk_payment_status"), "C9": expect_error("Amount cannot be negative"),
    "D1": check_D1, "D1b": check_D1b, "D2": check_D1, "D3": check_D3,
}
TITLES = {
    "A1": "Completed payments above agreed amount (must be 0 rows)", "A2": "Reviews on non-Completed assignments (must be 0 rows)",
    "B1": "Payment progress per assignment", "B2": "Fee UDF with 1,000.00", "B3": "Rating UDF = plain average",
    "B3b": "Rating UDF, unknown freelancer", "B4": "Foreign keys exist", "B5": "Sample sizes (10+ / 10+ / 1+)",
    "C1": "Overpayment rejected", "C2": "Review on Active assignment rejected", "C3": "Review on Cancelled assignment rejected",
    "C4": "Review for unknown assignment rejected", "C5": "Duplicate Client review rejected", "C6": "Rating 6 rejected",
    "C7": "Negative payment rejected", "C8": "Invalid payment status rejected", "C9": "Fee UDF negative amount rejected",
    "D1": "Valid Completed payment accepted", "D1b": "Delete recalculates payment status", "D2": "Pending payment not counted",
    "D3": "Review allowed after completion",
}

# ---------------------------------------------------------------- extra checks (test-case document IDs not in file 03)
def check_default_status(rc, out, err):
    r = rows_of(out)[1:]
    return (rc == 0 and r and r[0][0] == "Pending"), (f"default payment_status = {r[0][0]}; rolled back" if r else err_line(err))

def check_value(expected):
    def f(rc, out, err):
        r = rows_of(out)[1:]
        return (rc == 0 and r and r[0][0] == expected), (f"result {r[0][0]} (expected {expected})" if r else err_line(err))
    return f

def check_same_pair(rc, out, err):
    r = rows_of(out)[1:]
    ok = rc == 0 and r and r[0][1] == r[0][2] and r[0][1] not in ("", "NULL", "0.00")
    return ok, (f"freelancer {r[0][0]}: udf_result {r[0][1]} = plain_average {r[0][2]}" if r else err_line(err))

A_ = "(SELECT MIN(assignment_id) FROM Project_Assignment WHERE assignment_status = 'Active')"
C_ = "(SELECT MIN(assignment_id) FROM Project_Assignment WHERE assignment_status = 'Completed')"
EXTRA = [
    ("PAY-02", "Zero payment amount rejected",
     f"INSERT INTO Payment (assignment_id, amount_paid, payment_status) VALUES ({A_}, 0, 'Pending');", expect_error("chk_payment_amount")),
    ("PAY-06", "Default payment status is Pending",
     f"START TRANSACTION; SET @a = {A_}; INSERT INTO Payment (assignment_id, amount_paid) VALUES (@a, 1.00); "
     "SELECT payment_status FROM Payment WHERE payment_id = LAST_INSERT_ID(); ROLLBACK;", check_default_status),
    ("REV-02", "Rating 0 rejected",
     f"INSERT INTO Review (assignment_id, reviewer_type, rating) VALUES ({C_}, 'Freelancer', 0);", expect_error("chk_review_rating")),
    ("REV-04", "Reviewer type 'Admin' rejected",
     f"INSERT INTO Review (assignment_id, reviewer_type, rating) VALUES ({C_}, 'Admin', 4);", expect_error("chk_reviewer_type")),
    ("UDF-02", "Fee UDF with 5,000.00", "SELECT fn_calculate_platform_fee(5000.00);", check_value("500.00")),
    ("UDF-03", "Fee UDF with 10,000.00", "SELECT fn_calculate_platform_fee(10000.00);", check_value("1000.00")),
    ("UDF-04", "Fee UDF with 0.00", "SELECT fn_calculate_platform_fee(0.00);", check_value("0.00")),
    ("UDF-06", "Rating UDF, a second freelancer with Completed work",
     "SET @f1 = (SELECT freelancer_id FROM Project_Assignment WHERE assignment_status = 'Completed' ORDER BY assignment_id LIMIT 1); "
     "SET @f2 = (SELECT freelancer_id FROM Project_Assignment WHERE assignment_status = 'Completed' AND freelancer_id <> @f1 ORDER BY assignment_id LIMIT 1); "
     "SELECT @f2 AS freelancer_id, fn_freelancer_average_rating(@f2) AS udf_result, (SELECT ROUND(AVG(r.rating),2) FROM Review r JOIN Project_Assignment pa "
     "ON pa.assignment_id=r.assignment_id WHERE pa.freelancer_id=@f2 AND r.reviewer_type='Client') AS plain_average;", check_same_pair),
]
TRIGGERS = {"trg_update_payment_status", "trg_update_payment_status_after_update", "trg_update_payment_status_after_delete",
            "trg_prevent_overpayment_insert", "trg_prevent_overpayment_update", "trg_review_only_completed"}
TRIGGER_SQL = ("SELECT TRIGGER_NAME, EVENT_MANIPULATION AS event, ACTION_TIMING AS timing, EVENT_OBJECT_TABLE AS on_table "
               "FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA = 'ai_freelance_platform' AND EVENT_OBJECT_TABLE IN ('Payment', 'Review') ORDER BY EVENT_OBJECT_TABLE, TRIGGER_NAME;")


def run_tests(R, db, ev, results, extra=True):
    """Runs every test in file 03 (+ extra checks) against db. Used by this script and by run_group_db.py."""
    for bid, kind, sql in parse_blocks(F03.read_text(encoding="utf-8")):
        if bid not in EXPECT: continue
        sql = retarget(sql, db)
        # autocommit off + ROLLBACK: a test can never leave rows behind, even if the data is not what it expects
        rc, out, err = R.run("SET autocommit = 0;\n" + sql + "\nROLLBACK;", db)
        passed, observed = EXPECT[bid](rc, out, err)
        (ev / f"test_{bid}.txt").write_text(f"-- TEST {bid}: {TITLES[bid]}\n-- SQL run:\n{sql}\n\n-- RESULT:\n{out}{err}", encoding="utf-8")
        results.append({"id": bid, "title": TITLES[bid], "passed": bool(passed), "observed": observed, "output": (out + err).strip()})
        print(f"  {'PASS' if passed else 'FAIL'}  {bid:<7}{TITLES[bid]:<54}-> {observed}")
    if extra:
        for bid, title, sql, fn in EXTRA:
            rc, out, err = R.run("SET autocommit = 0;\n" + retarget(sql, db) + "\nROLLBACK;", db)
            passed, observed = fn(rc, out, err)
            (ev / f"test_{bid}.txt").write_text(f"-- TEST {bid}: {title}\n-- SQL run:\n{sql}\n\n-- RESULT:\n{out}{err}", encoding="utf-8")
            results.append({"id": bid, "title": title, "passed": bool(passed), "observed": observed, "output": (out + err).strip()})
            print(f"  {'PASS' if passed else 'FAIL'}  {bid:<7}{title:<54}-> {observed}")


def trigger_check(R, db, results, step):
    out, _ = step("show_triggers", retarget(TRIGGER_SQL, db), db)
    trg = [c[0] for c in rows_of(out)[1:]]
    ok = set(trg) == TRIGGERS and len(trg) == 6
    results.append({"id": "TRG-01", "title": "All 6 triggers exist", "passed": ok,
                    "observed": f"{len(trg)} triggers: {', '.join(trg)}", "output": out.strip()})
    print(f"  {'PASS' if ok else 'FAIL'}  TRG-01 All 6 triggers exist ({len(trg)} found)")


def make_parser(desc, default_db):
    ap = argparse.ArgumentParser(description=desc, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mysql", default=shutil.which("mysql") or shutil.which("mariadb") or "mysql", help="path to mysql / mariadb client")
    ap.add_argument("--host"); ap.add_argument("--port")
    ap.add_argument("--user", default="root"); ap.add_argument("--password", default="")
    ap.add_argument("--db", default=default_db)
    return ap


# ---------------------------------------------------------------- main
def main():
    ap = make_parser(__doc__, "m5_verify_test")
    ap.add_argument("--evidence", default=str(EVIDENCE_LOCAL))
    a = ap.parse_args()
    if a.db == REAL_DB:
        sys.exit("Refusing to run: the local test database must not be the real group database.")

    ev = Path(a.evidence); shutil.rmtree(ev, ignore_errors=True); ev.mkdir(parents=True)
    R = Runner(a); results = []; setup = []

    def step(name, sql, db=None, must_ok=True):
        rc, out, err = R.run(sql, db)
        (ev / f"setup_{len(setup)+1:02d}_{name}.txt").write_text(f"{out}\n{err}", encoding="utf-8")
        setup.append({"step": name, "ok": rc == 0})
        print(f"  [{'ok' if rc == 0 else 'FAILED'}] {name}")
        if must_ok and rc != 0:
            print(err); sys.exit(2)
        return out, err

    print(f"LOCAL TEST database: {a.db}  (the real database '{REAL_DB}' is NOT touched)")
    step("create_test_database", f"DROP DATABASE IF EXISTS `{a.db}`; CREATE DATABASE `{a.db}`;")
    step("mock_project_assignment", retarget(MOCK0.read_text(encoding="utf-8"), a.db), a.db)
    step("mock_extra_completed", retarget(MOCK1.read_text(encoding="utf-8"), a.db), a.db)
    step("schema_01_first_run", retarget(F01.read_text(encoding="utf-8"), a.db), a.db)
    step("schema_01_second_run", retarget(F01.read_text(encoding="utf-8"), a.db), a.db)
    out, _ = step("sample_data_02", retarget(F02.read_text(encoding="utf-8"), a.db), a.db)
    chk = rows_of(out)[1:]
    ok_sample = bool(chk) and all(c[-3:] == ["OK", "OK", "OK"] for c in chk)
    print(f"  [{'ok' if ok_sample else 'FAILED'}] file 02 final check: {chk[0] if chk else 'no result'}")
    trigger_check(R, a.db, results, step)
    step("table_structure", "SHOW CREATE TABLE Payment\\G SHOW CREATE TABLE Review\\G", a.db, must_ok=False)

    print("Running tests from 03_Member_5_Tests.sql and extra checks")
    run_tests(R, a.db, ev, results)

    rc, out, _ = R.run("SELECT (SELECT COUNT(*) FROM Payment), (SELECT COUNT(*) FROM Review);", a.db)
    counts_after = rows_of(out)[1]
    b5 = re.findall(r"\d+", next(r for r in results if r["id"] == "B5")["observed"])
    unchanged = counts_after == b5[:2]
    print(f"  {'PASS' if unchanged else 'FAIL'}  tests left the data unchanged (Payment/Review rows {counts_after})")

    expected_n = len(EXPECT) + len(EXTRA) + 1
    all_ok = all(r["passed"] for r in results) and ok_sample and unchanged and len(results) == expected_n
    server = rows_of(R.run("SELECT VERSION();")[1])[1][0]
    meta = {"run_at": datetime.datetime.now().isoformat(timespec="seconds"), "scope": "LOCAL TEST database (mock Project_Assignment)",
            "server": server, "test_database": a.db, "all_passed": all_ok, "sample_check_ok": ok_sample,
            "setup": setup, "results": results}
    (ev / "results.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("\nRESULT (LOCAL TEST):", "ALL TESTS PASSED" if all_ok else "SOME TESTS FAILED",
          f"({sum(r['passed'] for r in results)}/{expected_n})")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
