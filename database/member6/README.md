# Member 6 database files

Prepared by Sanuth (Member 6). The numbered SQL files are the single working copies of the Admin table, two reporting views, and report procedure:

1. `01_admin_table.sql`
2. `02_reporting_views.sql`
3. `03_report_procedure.sql`

Run them only after the agreed Member 1-5 schema is loaded. The views and procedure use current repository names and columns, including lower-case `freelancer` and Member 4's `Project_Assignment.payment_progress_status`. Member 1's schema remains a review draft; confirm it before the first combined run. These files have not yet been run on the final combined database.

The Flask application is in `application/member6/`. The group load order and outstanding owner actions are in `database/README_SHARED_SETUP.md`.
