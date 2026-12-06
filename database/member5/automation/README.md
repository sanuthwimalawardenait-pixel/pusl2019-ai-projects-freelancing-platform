# Member 5 – automation

| File | What it does |
| --- | --- |
| `run_shared_db.bat` / `run_shared_db.py` | The whole shared-database run in one go. It rebuilds **your own local** `ai_freelance_platform` from `database/full_install.sql` and adds `member4/07_review_test_data.sql`. Then it runs Member 5's files 01 and 02, every test of file 03, the app checks and both screenshot scripts, and updates the Word reports. It asks you to type `REBUILD` first. |
| `run_group_db.py` | Runs files 01 and 03 on an existing database and makes a backup first. File 02 runs only with `--run-sample-data --group-agreed "..."` and a typed confirmation. |
| `verify_member5.py` / `run_local_test.bat` | The same tests on a separate database, `m5_verify_test`, using the mock in `../test_only/`. |
| `smoke_test_flask.py` | Opens every Flask page and checks the database messages shown in the app. |
| `take_flask_screenshots.py` | Takes genuine browser screenshots of the six app pages and saves them to `screenshots/member5/01-06`. |
| `take_phpmyadmin_screenshots.py` | Takes genuine phpMyAdmin screenshots of the same SQL as file 03 and of the presentation demo, and saves them to `screenshots/member5/07-23`. |
| `update_reports.py` | Writes the real results into the Word reports in `docs/member5/`. |

Every test is rolled back, so the tests never change the shared data.

Settings: if XAMPP is not in `C:\xampp`, edit the `MYSQL` line in the `.bat` files. If MySQL root has a password, set `DB_PASSWORD` there. If phpMyAdmin asks for a login, add `--pma-user root --pma-password ...`.

The `evidence/` folder holds the real output of the local run. The `evidence_group_db/` folder holds the real output of the shared-database run.
