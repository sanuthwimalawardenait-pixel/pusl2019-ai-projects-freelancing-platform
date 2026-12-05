# Shared database setup

Prepared by Member 6 as integration support. This folder coordinates the members' own SQL files; it does not replace or claim authorship of their module SQL.

## Database

Use the shared database name `ai_freelance_platform` on MySQL/MariaDB. Run `00_create_shared_database.sql` once on the server that the group will use. It creates the database if missing and does not drop an existing database.

This repository stores SQL files; it is not itself a live database server. For the database to be shared, everyone must connect to the same MySQL/MariaDB server using credentials shared securely outside GitHub. Never commit passwords or a populated `.env` file.

## Planned integrated load order

Use a clean test database for the first combined run. Run table definitions and sample data in this order:

1. **Member 1:** final MySQL `freelancer` table SQL and its sample data. These files are not in the repo yet. The submitted Member 1 ZIP currently uses SQL Server syntax, so do not run it against this MySQL/MariaDB database.
2. **Member 2:** `member2/01_ddl.sql`, then `member2/02_sample_data.sql`, then `member2/03_test_accounts.sql`. The last script sets the shared test password for sample client records.
3. **Member 3:** `member3/03_m3_catalogue_schema.sql`, then `member3/03_m3_catalogue_data.sql`. The schema includes `ai_category`, `ai_skill`, `ai_service`, `freelancer_skill` and `freelancer_service`; it depends on Member 1's `freelancer` table.
4. **Member 4:** `member4/01_ddl.sql`, `02_stored_procedure1.sql`, `03_trigger1.sql`, `04_guard_triggers.sql`, then `05_sample_data.sql`. It depends on Member 1's `freelancer`, Member 2's `client`, and Member 3's `ai_skill` and `ai_service`.
5. **Member 5:** run only after the final Member 4 `Project_Assignment` exists. The current `member5/Member_5_Submission_SQL_Evidence.sql` is a reference/evidence script: it creates a separate demo `Project_Assignment` and uses demo IDs. Do not run it as-is in the combined database. Member 5's Payment/Review definitions and sample data need an integration version that references the real assignment rows.
6. **Member 6:** run the final Admin and reporting SQL after the shared schema and Member 5 integration are settled.

## Test scripts

Constraint and behavior tests may intentionally cause errors or change rows. Run them on a disposable test database, not during the initial table load or on the only copy of the group database. Member 4's `06_tests.sql` changes data; his `07_assignment_guard_test.sql` is intended to run after the Member 4 sample data.

## Current integration blockers

- Member 1's final MySQL-compatible SQL is still needed in the repository.
- Member 5's current SQL file is not a combined-database load script; it contains demo parent rows that conflict with Member 4's real table.
- Table and sample-data IDs must match the final files before combined tests and screenshots are captured.
