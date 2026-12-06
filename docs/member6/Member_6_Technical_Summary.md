# Member 6 Technical Summary

**Module:** Administration and reporting
**Member:** Sanuth Wimalawardena, Member 6 (Administration, Reporting and Final Report Manager)
**Project:** PUSL2019 Coursework C1, AI Projects and Services Freelancing Platform

Structured with the 15 headings from Section 12 of the member guide. Screenshots are in `screenshots/member6/`; its README lists each one.

## 1. Module introduction

The administration and reporting module is the control layer over the data the other five modules create. Administrators sign in, see platform activity at a glance, monitor projects and payments, and suspend or reactivate freelancer and client accounts. Managers use the reports page, which runs Stored Procedure 2 over the two reporting views, to analyse projects, payments and freelancer performance. The module reads other members' tables; the only data it changes there is `account_status`.

## 2. Features implemented

- Administrator sign-in with hashed passwords; suspended or inactive administrators are refused.
- Dashboard: counts of freelancers, clients, projects, proposals, assignments and payments, the total of completed payments, and the five newest projects.
- Account monitoring for freelancers and clients, with status change (Active / Suspended / Inactive).
- Project monitoring and payment monitoring pages.
- Reports page: PROJECTS, PAYMENTS and FREELANCERS reports through `sp_generate_report`, with date range and status filters. Invalid filters show the procedure's validation message.
- Complaints/disputes are **not** implemented.

## 3. Entities and tables created

One table: `admin`. Complaint is omitted because the group did not implement complaint handling. Member 6 also owns the integration files: `database/full_install.sql`, its builder `database/build_full_install.sh`, the combined ER diagram and the implemented database diagram.

## 4. Attributes, data types and constraints

| Column | Type | Constraints |
|---|---|---|
| `admin_id` | INT | PRIMARY KEY, AUTO_INCREMENT |
| `full_name` | VARCHAR(100) | NOT NULL, CHECK not blank |
| `email` | VARCHAR(100) | NOT NULL, UNIQUE (`uq_admin_email`), CHECK not blank |
| `password_hash` | VARCHAR(255) | NOT NULL |
| `admin_role` | VARCHAR(30) | NOT NULL, DEFAULT 'Platform Admin', CHECK IN ('Platform Admin', 'Support', 'Finance') |
| `created_date` | DATE | NOT NULL, DEFAULT current date |
| `account_status` | VARCHAR(20) | NOT NULL, DEFAULT 'Active', CHECK IN ('Active', 'Suspended', 'Inactive') |

## 5. Relationships and foreign keys

`admin` has no foreign keys. Admin monitoring of freelancers and clients is an action (an UPDATE of `freelancer.account_status` or `client.account_status`), not a stored relationship. The views and Stored Procedure 2 join other members' tables through their keys: `freelancer`, `Proposal`, `Project_Assignment`, `Review` (View 1) and `Project`, `Project_Assignment`, `Payment` (View 2). The combined diagram of all 19 foreign keys is in [combined_erd.md](combined_erd.md) and [database_diagram.md](database_diagram.md).

## 6. Assumptions

1. Each administrator has exactly one account, identified by a unique email.
2. Three roles are enough for this platform: Platform Admin, Support and Finance.
3. Reports are read-only over other members' tables.
4. A suspended freelancer cannot submit proposals; Member 4's `trg_proposal_guard` enforces this.
5. Only payments with status `Completed` count as paid in reports, matching Member 5's payment trigger.
6. Complaints/disputes are out of scope.

## 7. Relational mapping

1. Strong entity Admin becomes table `admin`; its key attribute becomes the primary key `admin_id`.
2. Email is a candidate key, enforced as UNIQUE.
3. Simple, single-valued attributes become columns; there are no multi-valued or composite attributes, so no extra tables are needed.
4. Admin takes part in no stored relationship, so no foreign key is added.

## 8. Normalization explanation up to 3NF

- **1NF:** each row is one administrator; every value is atomic (one role, one status, one email); there are no repeating groups.
- **2NF:** the primary key is the single column `admin_id`, so no attribute can depend on only part of the key.
- **3NF:** every non-key attribute describes the administrator identified by `admin_id`. No non-key attribute determines another (role and status are single values, not keys to stored descriptions), so there is no transitive dependency.

Full write-up: [admin_table_design.md](admin_table_design.md).

## 9. Data dictionary

See section 4 and [admin_table_design.md](admin_table_design.md), which adds a description for each field.

## 10. SQL code and screenshots

| Object | File | Purpose | Tables used |
|---|---|---|---|
| `admin` table | `database/member6/01_admin_table.sql` | Administrator accounts | — |
| View 1 `vw_freelancer_project_summary` | `database/member6/02_reporting_views.sql` | One row per freelancer: proposals, assignments (active/completed), total agreed amount, average client rating (2 dp), latest assignment start | freelancer, Proposal, Project_Assignment, Review |
| View 2 `vw_project_payment_summary` | `database/member6/02_reporting_views.sql` | One row per project: assignment, agreed amount, total paid (Completed payments), outstanding amount, payment progress | Project, Project_Assignment, Payment |
| SP 2 `sp_generate_report(type, start, end, status)` | `database/member6/03_report_procedure.sql` | Parameterised report; validates report type, date pair, date order and status | the two views, Payment, Project_Assignment, Project |
| Sample data | `database/member6/04_admin_sample_data.sql` | 10 administrators covering every role and status | admin |
| Tests | `database/member6/05_member6_tests.sql` | M6-T1 to M6-T8, each printing PASS/FAIL | all of the above |

Screenshots: `M6_Fig01_admin_create.png`, `M6_Fig03_view1_create.png`, `M6_Fig04_view1_output.png`, `M6_Fig05_view2_create.png`, `M6_Fig06_view2_output.png`, `M6_Fig07_sp2_create.png`, `M6_Fig08a/b/c_sp2_run.png`, `M6_Fig09_sp2_invalid.png`; test results in `M6_Fig17a`–`M6_Fig17e_tests.png`.

## 11. Sample data screenshots

`M6_Fig02_admin_data.png`: the 10 administrators (every column except the password hash).

## 12. UI screenshots

`M6_Fig10_UI_login.png`, `M6_Fig11_UI_dashboard.png`, `M6_Fig12_UI_accounts_status.png`, `M6_Fig13_UI_projects.png`, `M6_Fig14_UI_payments.png`, `M6_Fig15_UI_reports.png`, `M6_Fig16_UI_report_error.png`, `M6_Fig18_UI_suspended_admin.png`.

## 13. Test cases and actual results

Actual results below are from running `05_member6_tests.sql` after `full_install.sql` on an empty MySQL 8.0 database on 7 Dec 2026 (after Member 4's extra Completed assignments, `integration_drafts/03`). Screenshots of these runs are `M6_Fig17a`–`M6_Fig17e_tests.png`.

| ID | Scenario | Expected | Actual |
|---|---|---|---|
| M6-T1 | Dashboard counts vs `SELECT COUNT(*)` | Same numbers | 12 freelancers, 10 clients, 15 projects, 26 proposals, 10 assignments, 26 payments, 24,550.00 completed; the dashboard screenshot shows the same numbers. PASS |
| M6-T2 | Suspend freelancer 12, then submit a proposal | Status updated; proposal blocked | Blocked with "Freelancer account is not Active"; status restored. PASS |
| M6-T3 | View 1 vs hand count for two freelancers | Rows match | Freelancers 1 and 2 match on proposals, assignments, agreed amount and rating. PASS |
| M6-T4 | View 2 for partially paid projects | Paid and outstanding match Payment rows | Projects 3, 9 and 13 match. PASS |
| M6-T5 | SP 2 valid runs | Correct rows | PROJECTS/Completed: 5 rows; PAYMENTS 2026/Completed: 19 rows; FREELANCERS: 12 rows. PASS |
| M6-T6 | SP 2 no data and invalid input | Empty result; invalid input rejected | Future range returns 0 rows; all 5 invalid inputs rejected with a clear message. PASS |
| M6-T7 | Projects filtered by status | Correct filtered list | Open 5, Completed 5, In Progress 3, Assigned 1, Cancelled 1, the same as the projects page. PASS |
| M6-T8 | Combined script on an empty database | No errors; all FKs valid | `full_install.sql` loaded with no errors; 19 foreign keys listed |

## 14. Individual contribution

- Admin table, Views 1–2, Stored Procedure 2, admin sample data and the Member 6 test script.
- Flask administration and reporting module (`application/member6/`), including the fix that shows report validation messages instead of an error page.
- Integration: shared setup guide, the one-file `full_install.sql` and its builder, the Member 1 MySQL port draft (pending Member 1's approval), the combined ERD and the implemented database diagram.
- Combined application (`application/integrated/`): one server and home page that loads each member's Flask module unchanged under its own path, with a smoke test that opens every module's main pages.
- Handover checklists with tested draft fixes for Members 2, 4 and 5 (`docs/member6/handover/`), for the owners to review and commit themselves.
- Final group report compilation (in progress).
- Evidence: commit history on the public repository (filter by author) and the report compilation tracker.

## 15. Relevant references and AI use

- MySQL 8.0 Reference Manual: CREATE VIEW, CREATE PROCEDURE, SIGNAL, CHECK constraints. Oracle. Available at: https://dev.mysql.com/doc/refman/8.0/en/
- Flask 3 documentation. Pallets. Available at: https://flask.palletsprojects.com/
- Werkzeug security helpers (password hashing). Pallets. Available at: https://werkzeug.palletsprojects.com/

**AI use (for the Generative AI Declaration):** Claude (Anthropic) was used on 5–6 Dec 2026 to draft and review Member 6 SQL and application code, the admin sample data, the test script, the combined install script, the ER and database diagrams and this summary, and to debug integration problems. Each AI-assisted file says so in its header. Member 6 reviewed, ran and is responsible for all of it, and must be able to explain every line. This summary does not claim authorship of other members' schemas or application workflows.
