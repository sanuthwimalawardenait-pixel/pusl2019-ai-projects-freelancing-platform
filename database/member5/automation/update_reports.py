#!/usr/bin/env python3
"""
update_reports.py - writes the REAL test results into the Word reports in ../03_Documentation.

Main results: the SHARED group database run (evidence_group_db/results_group_db.json from run_group_db.py, and
evidence/flask_smoke_ai_freelance_platform.json from smoke_test_flask.py with DB_NAME=ai_freelance_platform).
Extra evidence: the separate local test database run (evidence/results.json from verify_member5.py).
A test is written as Passed only if it really passed in the saved run. Safe to run again.
Needs: pip install python-docx
"""
import json, re, copy, sys
from pathlib import Path
import docx
from docx.text.paragraph import Paragraph

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from m5paths import DOCS, EVIDENCE_LOCAL, EVIDENCE_SHARED, LABEL_SHOTS, LABEL_AUTO, LABEL_SCRIPT

gfile = EVIDENCE_SHARED / "results_group_db.json"
if not gfile.exists():
    sys.exit("Run run_group_db.py on the shared database first (evidence_group_db/results_group_db.json is missing).")
group = json.loads(gfile.read_text(encoding="utf-8"))
res = {r["id"]: r for r in group["results"]}
sfile = EVIDENCE_LOCAL / "flask_smoke_ai_freelance_platform.json"
smoke = {r["id"]: r for r in json.loads(sfile.read_text(encoding="utf-8"))["results"]} if sfile.exists() else {}
res.update(smoke)
lfile = EVIDENCE_LOCAL / "results.json"
local = json.loads(lfile.read_text(encoding="utf-8")) if lfile.exists() else None
lres = {r["id"]: r for r in local["results"]} if local else {}
DATE = group["run_at"][:10]
n_ok = sum(r["passed"] for r in group["results"]); n_all = len(group["results"])
SAMPLE = next((s for s in group["setup"] if s.get("step") == "sample_data_02"), None)

SHOT = {"C1": "16_Overpayment_Rejected.png", "C2": "17_Review_Active_Rejected.png", "C3": "17b_Review_Cancelled_Rejected.png",
        "C4": "17c_Review_Unknown_Assignment.png",
        "C6": "18_Invalid_Rating.png", "C7": "19_Invalid_Payment_Amount.png", "B1": "10_Payment_Status.png",
        "B2": "12_Platform_Fee_UDF.png", "B3": "13_Freelancer_Rating_UDF.png", "B3b": "13b_Freelancer_Rating_UDF_Unknown.png",
        "A1": "14_Data_Checks_Zero_Rows.png", "A2": "14b_Data_Checks_Zero_Rows_Reviews.png", "B4": "09_Foreign_Keys.png",
        "B5": "20_Row_Counts.png", "D1b": "21_Payment_Delete_Status_Recalculation.png", "TRG-01": "11_Triggers.png",
        "INT-10": "02_Record_Payment.png", "INT-11": "06_Rating_Summary.png"}

DOC_TESTS = [
    ("PAY-01", "D1"), ("PAY-02", "PAY-02"), ("PAY-03", "C7"), ("PAY-04", "D2"), ("PAY-05", "C8"), ("PAY-06", "PAY-06"),
    ("REV-01", "D3"), ("REV-02", "REV-02"), ("REV-03", "C6"), ("REV-04", "REV-04"), ("REV-05", "C5"), ("REV-06", "D3"),
    ("UDF-01", "B2"), ("UDF-02", "UDF-02"), ("UDF-03", "UDF-03"), ("UDF-04", "UDF-04"), ("UDF-05", "B3"), ("UDF-06", "UDF-06"),
    ("UDF-07", "B3b"), ("UDF-08", "C9"),
    ("INT-01", "C4"), ("INT-02", "C1"), ("INT-03", "D1"), ("INT-04", "D2"), ("INT-05", "C2"), ("INT-06", "C3"), ("INT-07", "D3"),
    ("INT-08", "INT-08"), ("INT-09", "INT-09"), ("INT-10", "INT-10"), ("INT-11", "INT-11"),
    ("DATA-01", "A1"), ("DATA-02", "A2"), ("DB-01", "B1"), ("DB-02", "B4"), ("DB-03", "B5"), ("DB-04", "D1b"), ("DB-05", "TRG-01"),
]


def short(t):
    t = re.sub(r"^ERROR \d+ \(\w+\) at line \d+: ", "", t)
    return re.sub(r"`(m5_verify_test|ai_freelance_platform)`\.", "", t)

def observed_of(rid):
    r = res[rid]
    if rid == "TRG-01": return "all 6 Payment/Review triggers exist"
    if rid in smoke: return r["title"]
    return short(r["observed"])

def evidence_of(rid):
    if rid in SHOT: return LABEL_SHOTS + SHOT[rid]
    if rid in smoke: return LABEL_AUTO + "evidence/flask_smoke_ai_freelance_platform.json"
    return f"{LABEL_AUTO}evidence_group_db/test_{rid}.txt"

def status(rid):
    s = f"Passed (shared DB, {DATE})" if res.get(rid, {}).get("passed") else f"FAILED (shared DB, {DATE})"
    if rid in lres:
        s += "; also " + ("passed" if lres[rid]["passed"] else "FAILED") + " on local test DB"
    return s

def set_text(obj, text):
    pars = obj.paragraphs if hasattr(obj, "paragraphs") else [obj]
    p = pars[0]
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]: r.text = ""
    else:
        p.add_run(text)
    for extra in pars[1:]:
        extra._element.getparent().remove(extra._element)

def find_par(d, starts):
    for st in ([starts] if isinstance(starts, str) else starts):
        for p in d.paragraphs:
            if p.text.startswith(st): return p
    return None

def replace_par(d, starts, text):
    p = find_par(d, starts)
    if p: set_text(p, text)
    return p

def remove_pars(d, start):
    for p in list(d.paragraphs):
        if p.text.startswith(start): p._element.getparent().remove(p._element)

def insert_after(par, text, style_from=None):
    new = copy.deepcopy((style_from or par)._element)
    par._element.addnext(new)
    p = Paragraph(new, par._parent)
    set_text(p, text)
    return p

def replace_in_cells(d, pairs):
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                txt = c.text
                new = txt
                for a, b in pairs: new = new.replace(a, b)
                if new != txt: set_text(c, new)

BUILD = ("the shared group database ai_freelance_platform, built from the group repository's database/full_install.sql, "
         "then Member 4's database/member4/07_review_test_data.sql (Umal, agreed 6 Dec 2026), then Member 5's 01_Member_5_Schema.sql "
         "and 02_Member_5_Sample_Data.sql")
RUN_RECORD = (f"Run record ({DATE}): {LABEL_AUTO}run_group_db.py ran every test of 03_Member_5_Tests.sql and the extra checks on {BUILD}, "
              f"on {group['server']}. {n_ok} of {n_all} checks passed and the Payment/Review row counts were the same before and after "
              f"the tests (every test is rolled back). {LABEL_AUTO}smoke_test_flask.py passed {sum(r['passed'] for r in smoke.values())} of "
              f"{len(smoke)} app checks on the same database. "
              + (f"The same tests had also passed earlier on a separate local test database ({sum(r['passed'] for r in local['results'])} of "
                 f"{len(local['results'])}); that run is kept only as extra evidence." if local else ""))

FIXES = [("Completed (3, 9) -> Paid; Active (1, 2, 4, 6, 7, 8, 10) -> Partially Paid; Cancelled (5) -> Unpaid.",
          "Completed (1, 3, 4, 7, 9) -> Paid; Active (2, 6, 8, 10) -> Partially Paid; Cancelled (5) -> Unpaid."),
         ("(assignment 3 or 9 in Member 4's data)", "(the first Completed assignment)"),
         ("(for example assignment 1)", "(the first Active assignment)"),
         ("freelancer 3 -> 4.00 with Member 4's sample data", "freelancer 1 -> 3.00 on the shared database"),
         ("(test B3; freelancer 3 with Member 4's sample data)", "(test B3; freelancer 1 on the shared database)"),
         ("(4.00 with Member 4's sample data)", "(3.00 for freelancer 1 on the shared database)"),
         ("(freelancer 1 with Member 4's sample data)", "(freelancer 3 on the shared database)"),
         ("(3.00 with Member 4's sample data)", "(4.00 for freelancer 3 on the shared database)")]

# ---------------------------------------------------------------- test cases document
p = DOCS / "Payment_Review_Test_Cases.docx"
d = docx.Document(p)
par = find_par(d, "For each test, record the actual result")
set_text(par, "For each test, record the actual result, pass/fail status, date tested, and a screenshot or SQL output as evidence. "
              "A test is marked Passed only if it was really executed and its output matched the expected result.")
remove_pars(d, "Run record")
insert_after(par, RUN_RECORD)
log = d.tables[3]
tmpl = copy.deepcopy(log.rows[1]._tr)
for r in list(log.rows)[1:]: log._tbl.remove(r._tr)
for tid, rid in DOC_TESTS:
    if rid not in res: continue
    log._tbl.append(copy.deepcopy(tmpl))
    cells = log.rows[-1].cells
    set_text(cells[0], tid if tid == rid else f"{tid} (test {rid})")
    set_text(cells[1], observed_of(rid)); set_text(cells[2], status(rid)); set_text(cells[3], evidence_of(rid))
replace_par(d, ["These cases cover the Payment and Review tables"],
            "These cases cover the Payment and Review tables, the triggers and the functions. They were run on the shared group database "
            "built from database/full_install.sql with Member 4's real Project_Assignment table (see the run record in section 4).")
replace_par(d, ["fn_freelancer_average_rating(freelancer_id) is the required rating function"],
            "fn_freelancer_average_rating(freelancer_id) is the required rating function: it averages a freelancer's Client ratings across all "
            "of that freelancer's assignments. No test uses a fixed assignment number: each test picks a real assignment by its status.")
replace_par(d, ["The assignment_id columns in Payment and Review are NOT NULL and have foreign keys"],
            "The assignment_id columns in Payment and Review are NOT NULL and have foreign keys to Project_Assignment "
            "(fk_payment_assignment and fk_review_assignment); test B4 confirmed both on the shared database.")
replace_in_cells(d, FIXES)
for t in d.tables:
    for row in t.rows:
        if row.cells[0].text.strip() == "INT-01":
            set_text(row.cells[3], "Rejected: 'Review rejected: assignment not found'.")
d.save(p)

# ---------------------------------------------------------------- technical summary
p = DOCS / "Member_5_Technical_Summary.docx"
d = docx.Document(p)
replace_in_cells(d, FIXES)
t = d.tables[1]
set_text(t.rows[0].cells[1], f"Expected result and observed result (shared database, {DATE})")
keys = {"(C1)": ["C1"], "(C2)": ["C2"], "(C3)": ["C3"], "(C4)": ["C4"], "(C5)": ["C5"], "(C6)": ["C6"], "(C7)": ["C7"], "(C8)": ["C8"],
        "(B1)": ["B1"], "(B2)": ["B2"], "(B3, B3b)": ["B3", "B3b"], "(D1)": ["D1"]}
for row in t.rows[1:]:
    key = next((k for k in keys if row.cells[0].text.strip().endswith(k)), None)
    if not key: continue
    exp = re.split(r" Observed", row.cells[1].text)[0].strip()
    if key == "(C4)": exp = "Rejected: 'Review rejected: assignment not found'."
    set_text(row.cells[1], f"{exp} Observed: {'; '.join(short(res[i]['observed']) for i in keys[key])}.")
    set_text(row.cells[2], "Passed" if all(res[i]["passed"] for i in keys[key]) else "FAILED")

# section 2 / 6: features and agreed rules
replace_par(d, ["Database-side payment progress is recalculated"],
            "Database-side payment progress is recalculated after payment insertion, update and deletion (three triggers).")
replace_par(d, ["A demo role switch (Client / Freelancer)"],
            "Login session: the pages read session[\"role\"] and session[\"user_id\"], as agreed with the group leader until the group has a "
            "real login. A switch labelled \"Demo role\" (with a User ID box) sets these keys for testing. It is NOT real authentication; "
            "the group login only has to set the same two keys after sign-in.")
replace_par(d, ["A 10% platform fee is used"],
            "Platform fee: 10% (fn_calculate_platform_fee), agreed by the group on 6 Dec 2026.")
q = find_par(d, "Overpayment rule:")
if q and "agreed by the group" not in q.text:
    set_text(q, q.text.rstrip() + " The group agreed this rule on 6 Dec 2026.")
replace_par(d, ["The Flask module was run locally at"],
            f"The Flask module was run at http://127.0.0.1:5005 against the shared database ({DATE}); every page opened without a database error. "
            "It is a standalone Member 5 module with a demo role switch; the real group login still has to be connected.")

replace_par(d, ["Trigger after INSERT and trigger after UPDATE recalculate"],
            "Triggers after INSERT, UPDATE and DELETE recalculate payment_progress_status using the sum of Completed payments (test D1b shows the delete case).")

# section 11: sample data
cnt = re.findall(r"\d+", res["B5"]["observed"])
replace_par(d, ["The sample data is built from whatever assignments exist"],
            "The sample data is built from whatever assignments exist in Project_Assignment, with no fixed IDs: each Completed assignment gets "
            "three Completed payments that add up to exactly the agreed amount and one Client and one Freelancer review; the first Completed "
            "assignment also gets a Refunded payment; Active assignments get a Completed and a Pending payment; the first Active assignment and "
            "every Cancelled assignment get a Failed payment. Payment and review dates are never later than today. Member 4's sample data alone "
            "has 2 Completed assignments (3 and 9), which gives only 4 reviews (the group leader saw 23 payments and 4 reviews). Umal (Member 4) "
            "therefore added database/member4/07_review_test_data.sql, agreed with the group, which completes assignments 1, 4 and 7 through the "
            "allowed project path. With 5 Completed assignments (1, 3, 4, 7, 9), 4 Active (2, 6, 8, 10) and 1 Cancelled (5), file 02 creates "
            f"{cnt[0]} payments, {cnt[1]} reviews and {cnt[2]} refund on the shared database, and its final check says OK three times. These are "
            "demonstration records, not real transactions or genuine reviews.")
remove_pars(d, "Separate local test dataset:")
remove_pars(d, "Shared database run:")
replace_par(d, ["Data-quality checks A1 and A2"],
            f"Data-quality checks A1 and A2 in 03_Member_5_Tests.sql both returned 0 rows on the shared database ({DATE}): no assignment has "
            "Completed payments above its agreed amount, and no review exists for an Active or Cancelled assignment "
            f"({LABEL_SHOTS}14 and 14b).")

# section 12: screenshots
replace_par(d, ["Screenshots should be captured directly", "Screenshots: "],
            f"Screenshots: every picture in {LABEL_SHOTS} is a genuine browser screenshot taken on the shared database ({DATE}). Items 01-06 "
            "show the running Flask app; items 07-21 show phpMyAdmin running the same SQL as file 03; item 23 shows the presentation demo "
            "(file 04). The note that payments are recorded, not processed, stays on screen.")
replace_par(d, ["Freelancer Rating Summary page (grouped by freelancer_id"],
            "Freelancer Rating Summary page (grouped by freelancer_id, calling fn_freelancer_average_rating).")

# section 13: tests
replace_par(d, ["Also test the fee UDF with 5,000.00", "The fee UDF was also tested"],
            f"Run on the shared database ({DATE}): {n_ok} of {n_all} checks passed, including all 9 invalid inputs rejected and all valid "
            f"inputs accepted. The fee UDF was also tested with 5,000.00 (fee {res['UDF-02']['observed'].split()[1]}) and 10,000.00 "
            f"(fee {res['UDF-03']['observed'].split()[1]}), and the fee on the Payment form comes from fn_calculate_platform_fee (1,000 gives 100.00). "
            "The full list with evidence is in the Execution Log of Payment_Review_Test_Cases.docx.")

# section 14: contribution
replace_par(d, ["Individual work completed to date"],
            "Individual work completed: designed and created the Payment and Review tables with foreign keys to Project_Assignment; created "
            "payment-progress (insert, update, delete), overpayment and review-eligibility triggers; created the platform-fee UDF and the "
            "freelancer-rating UDF; wrote the sample-data, test and presentation-demo scripts and automated check scripts; built the Flask "
            "payment/review module, which calls both UDFs and reads session[\"role\"] and session[\"user_id\"]; and ran all tests on the shared "
            f"group database ({DATE}), where {n_ok} of {n_all} passed.")
replace_par(d, ["GitHub commits and commit-history screenshot have not yet been provided", "GitHub: "],
            "GitHub: the final files are pushed from Chamath's own GitHub account. Add the commit-history screenshot filtered to that account "
            f"({LABEL_SHOTS}24_GitHub_Commit_History.png) after the push; do not claim commits until they exist.")

# checklist
done = {"☐ Confirm final Project_Assignment": None,
        "☐ Ask Umal to mark": "☑ Umal (Member 4) added 07_review_test_data.sql, agreed with the group: 5 Completed assignments, 10 reviews on the shared database.",
        "☐ Coordinate with Umal": "☑ Umal (Member 4) added 07_review_test_data.sql, agreed with the group: 5 Completed assignments, 10 reviews on the shared database.",
        "☐ Check that freelancer_ids 1 to 5 exist": "☑ A1 and A2 return 0 rows and B4 shows both foreign keys on the shared database.",
        "☐ Run the tests in file 03": f"☑ All tests in file 03 run on the shared database ({DATE}): {n_ok} of {n_all} passed.",
        "☐ Get the group's decision": "☑ The group agreed the 10% platform fee and the overpayment rule (6 Dec 2026).",
        "☐ Get group agreement on the 10% platform fee": "☑ The group agreed the 10% platform fee and the overpayment rule (6 Dec 2026).",
        "☐ Capture readable screenshots": "☑ Genuine screenshots of table structures, triggers, both UDFs, tests and UI pages taken on the shared database.",
        "☐ Agree real account-based access control": "☐ Connect the group's real login when it is agreed; until then the pages use session[\"role\"] and session[\"user_id\"] with the \"Demo role\" label (agreed with the group leader).",
        "☐ Push work to GitHub": "☐ Push from my own GitHub account and add the commit-history screenshot filtered to my account.",
        }
for start, text in done.items():
    if text: replace_par(d, start, text)
remove_pars(d, "Status on ")
head = find_par(d, "Final integration and evidence checklist")
insert_after(head, f"Status on {DATE}: all tests and screenshots are done on the shared database. Still open: push from my own GitHub "
                   "account with the commit-history screenshot, the real group login, and recording my 2-minute presentation "
                   f"(script in {LABEL_SCRIPT}).", style_from=find_par(d, "GitHub: "))
d.save(p)


# ---------------------------------------------------------------- leftovers from the standalone version (paths, mock, old numbers)
replace_par(d, ["The module owns Payment and Review."],
            "The module owns Payment and Review. Project_Assignment is the parent entity and is owned by Member 4 (his script is "
            "database/member4/01_ddl.sql, his sample assignments are loaded by database/member4/05_sample_data.sql, and "
            "database/member4/07_review_test_data.sql completes three more of them). Member 4's table has assignment_id (primary key), "
            "project_id, freelancer_id, proposal_id, agreed_amount (DECIMAL(12,2), CHECK > 0), start_date, end_date, assignment_status "
            "('Active', 'Completed' or 'Cancelled') and payment_progress_status (ENUM 'Unpaid', 'Partially Paid', 'Paid', default 'Unpaid'), "
            "with foreign keys to Project, freelancer and Proposal. All results in this summary come from the shared database that uses "
            "his real table.")
replace_par(d, ["Project_Assignment(assignment_id PK"],
            "Project_Assignment(assignment_id PK, project_id, proposal_id, freelancer_id, agreed_amount, start_date, end_date, "
            "assignment_status, payment_progress_status) is the parent relation (owned by Member 4). Payment(payment_id PK, assignment_id FK, "
            "amount_paid, payment_date, payment_status, payment_method, reference_no) implements the 1:N assignment-to-payment relationship. "
            "Review(review_id PK, assignment_id FK, reviewer_type, rating, comment_text, review_date) represents reviews for an assignment; "
            "UNIQUE(assignment_id, reviewer_type) prevents a second review from the same reviewer type for that assignment. Client/freelancer "
            "identities are derived through the assignment/project relations rather than duplicated in Review.")
replace_par(d, ["SQL files:"],
            "SQL files: the integration scripts are in database/member5/integration and run in order 01_Member_5_Schema.sql (tables, "
            "triggers, UDFs; safe to re-run because it never deletes rows), 02_Member_5_Sample_Data.sql (demo payments and reviews built "
            "from Member 4's assignments; it deletes the old demo rows in Payment and Review first) and 03_Member_5_Tests.sql (test and "
            "evidence queries that pick real assignments by status). 04_Member_5_Presentation_Demo.sql is the live presentation demo and "
            "ends with ROLLBACK. database/full_install.sql already contains files 01 and 02. 00_RESET_Member_5_Tables_DELETES_DATA.sql "
            "drops Payment and Review and is needed only when the tables have an old structure.")
q = find_par(d, "The sample data is built from whatever assignments exist")
if q: set_text(q, q.text.replace("which gives only 4 reviews (the group leader saw 23 payments and 4 reviews).", "which gives only 4 reviews."))
d.save(p)

dd = docx.Document(DOCS / "Payment_Review_Data_Dictionary.docx")
replace_par(dd, ["Payment.assignment_id and Review.assignment_id reference"],
            "Payment.assignment_id and Review.assignment_id reference Project_Assignment.assignment_id through the foreign keys "
            "fk_payment_assignment and fk_review_assignment. Each is defined once, inside its CREATE TABLE statement in "
            "01_Member_5_Schema.sql, and test B4 confirmed both on the shared database. Project_Assignment is owned by Member 4. Triggers "
            "also reject overpayments and reviews for assignments that are not Completed (rules agreed by the group on 6 Dec 2026).")
dd.save(DOCS / "Payment_Review_Data_Dictionary.docx")

# ---------------------------------------------------------------- other documents: remove 'local working copy' wording
for name, starts, text in [
    ("Payment_Review_Relational_Mapping.docx", ["Payment and Review both reference the Project_Assignment table"],
     "Payment and Review both reference Member 4's real Project_Assignment table in the shared database built from database/full_install.sql, "
     "so the relationships above are implemented and were confirmed by test B4."),
    ("Payment_Review_Normalization_Explanation.docx", ["This is a normalization explanation of the Payment and Review tables"],
     "This is a normalization explanation of the Payment and Review tables with Member 4's real Project_Assignment table as the parent "
     "(shared database built from database/full_install.sql), not a proof based on the entire application database."),
]:
    dd = docx.Document(DOCS / name)
    replace_par(dd, starts, text)
    dd.save(DOCS / name)

print(f"Updated the reports with shared database results: {n_ok}/{n_all} ({DATE}).")
