# Member 6 administration and reporting app

Prepared by Sanuth (Member 6). This app provides administrator sign-in, platform counts, freelancer/client account-status management, project and payment monitoring, and reports through the Member 6 SQL views and procedure.

## Database prerequisites

Use MySQL/MariaDB with the shared database name `ai_freelance_platform`. Run the approved member schemas and sample data in the order in `database/README_SHARED_SETUP.md`, then run:

1. `database/member6/01_admin_table.sql`
2. `database/member6/02_reporting_views.sql`
3. `database/member6/03_report_procedure.sql`

The reporting SQL assumes the column names currently present in the repository schemas. Member 1's freelancer SQL is still an integration-review draft, so confirm the final schema and rerun the database integration before treating this app as group-ready. No database is bundled with the source.

## Start locally

From this directory, create a virtual environment, install `requirements.txt`, copy `.env.example` to `.env`, and set a long random `SECRET_KEY` and your own database credentials. Then create an administrator:

```sh
python create_admin.py
```

The password is entered interactively and stored as a Werkzeug password hash. It is never printed or written into SQL. Start the app with `flask --app app run --port 5006`; set `FLASK_DEBUG=1` only for local development.

## Scope and status

The interface uses parameterized database queries and validates account-status choices. It does not create freelancers, clients, projects, or payments; those workflows belong to other members. Reports depend on `vw_freelancer_project_summary`, `vw_project_payment_summary`, and `sp_generate_report`. The app and SQL have not yet been run against the final combined group database; capture real screenshots after that integration succeeds.
