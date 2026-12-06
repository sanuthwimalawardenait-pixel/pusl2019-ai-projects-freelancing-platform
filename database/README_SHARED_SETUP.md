# Shared database setup

Prepared by Member 6 as integration support. This folder coordinates the members' own SQL files; it does not replace or claim authorship of their module SQL.

## Database

Use the shared database name `ai_freelance_platform` on MySQL/MariaDB. Run `00_create_shared_database.sql` once on the server that the group will use. It creates the database if missing and does not drop an existing database.

This repository stores SQL files; it is not itself a live database server. For the database to be shared, everyone must connect to the same MySQL/MariaDB server using credentials shared securely outside GitHub. Never commit passwords or a populated `.env` file.

## One-step install

`full_install.sql` contains every file below in the right order. On an empty MySQL 8 server run:

```
mysql -u root -p < database/full_install.sql
```

It is generated: after changing any member's SQL file, rebuild it with `sh database/build_full_install.sh` and commit both. On 6 Dec 2026 it loaded with no errors on an empty MySQL 8.0 database. Member 6's tests are in `member6/05_member6_tests.sql`.

## Planned integrated load order

Use a clean test database for the first combined run. Run table definitions and sample data in this order:

1. **Member 1:** review `integration_drafts/01_member1_mysql_schema_review.sql` as a MySQL/MariaDB port of the SQL Server schema Shenal sent. It creates `freelancer` and `freelancer_profile`, including a generated `full_name` column for Member 4's app. This is a Member 6 draft for Shenal to review; it is not his approved final SQL. His PHP app still uses SQL Server/SQLSRV and also needs conversion before it can connect to this database.
2. **Member 2:** run `member2/01_ddl.sql`, then `integration_drafts/02_member2_full_name_compatibility.sql`, then `member2/02_sample_data.sql` and `member2/03_test_accounts.sql`. The compatibility migration adds the `client.full_name` generated column Member 4's current app selects.
3. **Member 3:** run `member3/03_m3_catalogue_schema.sql`, then `member3/03_m3_catalogue_data.sql`. The schema includes `ai_category`, `ai_skill`, `ai_service`, `freelancer_skill` and `freelancer_service`; it depends on Member 1's `freelancer` table.
4. **Member 4:** run `member4/01_ddl.sql`, `02_stored_procedure1.sql`, `03_trigger1.sql`, `04_guard_triggers.sql`, then `05_sample_data.sql`. It depends on Member 1's `freelancer`, Member 2's `client`, and Member 3's `ai_skill` and `ai_service`. Its `01_ddl.sql` drops and recreates Member 4's tables, so only run it against the clean integration database.
5. **Member 5:** after Member 4's real `Project_Assignment` and sample data are loaded, review the scripts in [member5/integration/](member5/integration/). Run `01_Member_5_Schema.sql`, then `02_Member_5_Sample_Data.sql`, then `03_Member_5_Tests.sql` on a disposable test database. Member 6 corrected a literal newline syntax typo in the submitted schema file while staging it; Member 5 should review this edit. The optional `00_RESET...` deletes Member 5 data and should only be run when both tables exist and their rows can be discarded. The sample-data script also deletes Payment/Review rows and resets assignment payment statuses. Confirm the fee rate, overpayment rule, and review timing before finalizing.
6. **Member 6:** run `member6/01_admin_table.sql`, `02_reporting_views.sql`, `03_report_procedure.sql` and `04_admin_sample_data.sql`. `05_member6_tests.sql` is the test script; run it on a disposable copy.

## Readiness and remaining owner actions

This status is based on files currently in the repository. It does not mean the scripts have passed a combined database run.

| Owner | Current files/status | Remaining action |
| --- | --- | --- |
| **Member 1 – Shenal** | Only the Member 6 MySQL port draft is in the database folder. | Review/replace it with approved MySQL SQL, confirm its columns with Members 3 and 4, and make the app use the agreed database. |
| **Member 2 – Pavindu** | Client/organization DDL, sample data and test-account files are present. | Confirm the `client.full_name` compatibility column and verify the module after the shared schema is loaded. |
| **Member 3 – Chandimal** | Catalogue schema/data and application files are present. | Re-run module checks after Member 1's freelancer schema is approved and loaded. |
| **Member 4 – Umal** | Project/assignment SQL and application files are present. | Verify the required Member 1/2/3 columns, then run the project flow against the combined database. |
| **Member 5 – Chamath** | Payment/review SQL, app, docs and evidence are present; the integration schema includes a staging correction. | Review that correction, confirm the payment/review rules with the group, then test against Member 4's final assignment table. |
| **Member 6 – Sanuth** | Admin/reporting SQL, Flask screens and a technical summary are prepared. | Run them on the approved combined schema, resolve runtime conflicts, then capture real evidence. |
| **Group** | No successful combined database run is recorded here. | Load modules in order on a disposable database, resolve conflicts with the owners, and capture integration evidence. |

## Test scripts

Constraint and behavior tests may intentionally cause errors or change rows. Run them on a disposable test database, not during the initial table load or on the only copy of the group database. Member 4's `06_tests.sql` changes data; his `07_assignment_guard_test.sql` is intended to run after the Member 4 sample data.

## Notes

The scripts in `integration_drafts/` were prepared by Member 6 as integration support. Their module owners need to review them; they are not to be reported as authored by Members 1, 2, or 5. No database server or shared credentials are configured through this repository.
