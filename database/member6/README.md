# Member 6 database files

Prepared by Sanuth (Member 6). The numbered SQL files are the single working copies of the Admin table, two reporting views, and report procedure:

1. `01_admin_table.sql`
2. `02_reporting_views.sql`
3. `03_report_procedure.sql`
4. `04_admin_sample_data.sql` (10 demo admins; the demo password is written at the top of the file)
5. `05_member6_tests.sql` (tests M6-T1 to M6-T8; each prints PASS/FAIL. Run on a disposable copy)

Run them only after the agreed Member 1-5 schema is loaded. The views and procedure use current repository names and columns, including lower-case `freelancer` and Member 4's `Project_Assignment.payment_progress_status`. Member 1's schema remains a review draft; confirm it before the first combined run. On 6 Dec 2026 all files loaded without errors on an empty MySQL 8.0 database through `database/full_install.sql`, and every check in `05_member6_tests.sql` passed.

The Flask application is in `application/member6/`. The group load order and outstanding owner actions are in `database/README_SHARED_SETUP.md`.
