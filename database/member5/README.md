# Member 5 – Payment and Review SQL

Author: Member 5 (Chamath). Member 6 (Sanuth) staged the first version and corrected a literal newline typo in `01_Member_5_Schema.sql`; that correction is kept and credited in the file.

## Integration scripts (`integration/`)

They run after Members 1–3 and Member 4's real `Project_Assignment` table and sample data are loaded. `database/full_install.sql` already contains files 01 and 02 in the right order.

1. `01_Member_5_Schema.sql`: Payment and Review tables, foreign keys to `Project_Assignment`, the triggers and the two functions. It is safe to run again, because it never deletes rows.
2. `02_Member_5_Sample_Data.sql`: demonstration rows built from the assignments that exist. **It deletes all Payment and Review rows and resets `payment_progress_status`.** Use it only on a fresh install, or after warning the group.
3. `03_Member_5_Tests.sql`: verification queries and tests that are meant to fail. Sections C and D are commented out; run one block at a time.
4. `04_Member_5_Presentation_Demo.sql`: the live presentation demo. It shows a partial and then a final payment, both functions, and a review updating the average rating. It ends with `ROLLBACK`, so nothing is saved.
5. `00_RESET_Member_5_Tables_DELETES_DATA.sql`: optional and destructive. Skip it on a first setup.

## Agreed rules (6 Dec 2026)

- Platform fee: 10% (`fn_calculate_platform_fee`).
- Overpayment: a Completed payment is rejected if the Completed total would go above `agreed_amount`. Pending, Failed and Refunded payments do not count.
- Reviews are allowed only on Completed assignments. A review for an assignment that does not exist is rejected with "Review rejected: assignment not found".

## 10 reviews

Each Completed assignment can have one Client and one Freelancer review. Member 4's `05_sample_data.sql` has 2 Completed assignments, which gives only 4 reviews. Umal's `database/member4/07_review_test_data.sql` completes assignments 1, 4 and 7. Run it after `05_sample_data.sql`, then run file 02 again. That gives 5 Completed assignments, 26 payments, 10 reviews and 1 refund.

## Shared-database test results (6 Dec 2026)

The database was built from `full_install.sql`, then `member4/07_review_test_data.sql`, then files 01 and 02. Every test of file 03 plus the extra checks passed (30 of 30). Every test is rolled back, so the row counts stayed the same. The real output is in `automation/evidence_group_db/`, and the screenshots are in `screenshots/member5/`.

## Automation (`automation/`)

- `run_shared_db.bat` (Windows + XAMPP, with Apache and MySQL started) does the whole run above in one go. It rebuilds your **own local** `ai_freelance_platform` from `full_install.sql`, adds Umal's 07 file, loads Member 5's files, runs all tests, checks the app, takes the screenshots and updates the Word reports.
- `run_local_test.bat` runs the same tests on a separate database, `m5_verify_test`, using the mock in `test_only/`.

## Test-only files (`test_only/`)

These are a mock `Project_Assignment` table and 3 extra Completed assignments, for the separate `m5_verify_test` database only. Never run them on `ai_freelance_platform`.

`Member_5_Submission_SQL_Evidence.sql` is the earlier standalone evidence script. Do not run it with the integration scripts.
