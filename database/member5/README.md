# Member 5 – Payment and Review SQL

## Canonical integration scripts

Use the scripts in `integration/` against a test database after the real Member 4 `Project_Assignment` table and its sample data are loaded:

1. `01_Member_5_Schema.sql` creates Payment and Review, their constraints, triggers and functions. Member 6 corrected a literal newline syntax typo while staging Member 5's submitted file; Member 5 should review the correction.
2. `02_Member_5_Sample_Data.sql` creates demonstration rows from the assignments that exist. It **deletes existing Payment and Review rows** and resets assignment payment status, so use only when those changes are safe.
3. `03_Member_5_Tests.sql` contains verification queries and intentionally failing cases. Run on a disposable test database and record actual results.

`00_RESET_Member_5_Tables_DELETES_DATA.sql` is optional and destructive. Run it only if both tables already exist, their rows can be deleted, and their old structure must be replaced. Skip it on a first setup.

## Evidence-only source

`Member_5_Submission_SQL_Evidence.sql` is the earlier demonstration/evidence script. It creates a mock `Project_Assignment` table and must not be run as part of the combined database. Do not run it alongside the canonical integration scripts.

The 10% fee and overpayment/review policies are working assumptions that the group must confirm. The scripts have not been run against the final combined database; Member 5 should review and test them before calling them final.
