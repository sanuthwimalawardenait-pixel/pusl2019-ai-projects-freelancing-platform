# Member 6 Technical Summary

**Module:** Administration and reporting  
**Member:** Sanuth, Member 6  
**Project:** PUSL2019 Coursework C1, AI Projects and Services Freelancing Platform

## Module purpose

The administration module gives an authorized administrator a read-only overview of platform activity, allows client and freelancer account status updates, and provides project, payment and reporting screens. It reads the tables owned by the other members and does not create their project, payment or catalogue records.

## Database design

The `admin` table stores administrator identity, sign-in hash, role, account status and creation date. `admin_id` is the primary key and `email` is unique. The schema enforces nonblank names and email values and restricts role and account status to the values documented in the SQL file. Passwords are hashed in the application; no password or seeded account is included in the schema SQL.

The `admin_table_design.md` document contains the Member 6 data dictionary, relational mapping and 1NF-to-3NF explanation. Complaints are omitted because the group has not implemented a complaint workflow.

## Reporting objects

`vw_freelancer_project_summary` returns one row per freelancer with proposal and assignment counts, active/completed assignment counts, agreed value, average client review rating and latest assignment start date.

`vw_project_payment_summary` returns project and assignment details, completed payments, outstanding balance and the payment progress status maintained on `Project_Assignment` by Member 5's payment trigger.

`sp_generate_report` supports project, payment and freelancer reports. It validates the report type, paired date range, date ordering and optional status filter. Payment reports require a date range.

## Application

The Flask application provides administrator sign-in, a dashboard, account status management for clients and freelancers, project and payment monitoring, and report generation through the stored procedure. It uses parameterized SQL, checks administrator account status, verifies Werkzeug password hashes and includes CSRF tokens on POST forms. Database credentials and the Flask secret are configured through environment variables; `.env` is excluded from Git.

## Integration assumptions and status

The code targets MySQL/MariaDB and the table names currently in the repository. It assumes Member 1's `freelancer` table has `freelancer_id`, `first_name`, `last_name` and `account_status`; Member 2's `client` table has the corresponding fields; and Members 3–5 have loaded their catalogue, project, assignment, payment and review tables. Member 1's schema is still a review draft, so these assumptions must be checked against the group's approved schema before integration.

**Testing status:** the Python source passed a syntax compilation check. The application and reporting SQL have not been run against the combined group database. No database output screenshots are claimed here. Capture real login, dashboard, account update, report and SQL result evidence after the shared database run succeeds.

## Attribution

Prepared for Sanuth (Member 6) with implementation assistance. Review and understand the code, and include accurate assistance details in the group's required declaration. The module SQL and Flask source are credited to Member 6; this summary does not claim authorship of other members' schemas or application workflows.
