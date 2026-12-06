# Member 6 screenshots

Taken on 6 Dec 2026 from a MySQL 8.0 database loaded from `database/full_install.sql`, with the Member 6 app (`application/member6`) running on port 5006.

| File | Shows |
|---|---|
| M6_Fig01_admin_create.png | `admin` table definition and `DESCRIBE admin` |
| M6_Fig02_admin_data.png | The 10 sample administrators |
| M6_Fig03_view1_create.png | View 1 `vw_freelancer_project_summary` definition |
| M6_Fig04_view1_output.png | View 1 output |
| M6_Fig05_view2_create.png | View 2 `vw_project_payment_summary` definition |
| M6_Fig06_view2_output.png | View 2 output |
| M6_Fig07_sp2_create.png | Stored Procedure 2 `sp_generate_report` definition |
| M6_Fig08a_sp2_run.png | SP 2: PROJECTS report, status Completed |
| M6_Fig08b_sp2_run.png | SP 2: PAYMENTS report, November 2026, Completed |
| M6_Fig08c_sp2_run.png | SP 2: FREELANCERS report |
| M6_Fig09_sp2_invalid.png | SP 2 rejecting a reversed date range and an unknown report type |
| M6_Fig10_UI_login.png | Admin sign-in page |
| M6_Fig11_UI_dashboard.png | Dashboard counts |
| M6_Fig12_UI_accounts_status.png | Freelancer 12 suspended, with the success message (set back to Active afterwards) |
| M6_Fig13_UI_projects.png | Projects page |
| M6_Fig14_UI_payments.png | Payments page |
| M6_Fig15_UI_reports.png | Reports page, PROJECTS report |
| M6_Fig16_UI_report_error.png | Reports page, validation error for a reversed date range |
| M6_Fig17a_tests.png | Tests M6-T8 (foreign keys) and M6-T1 (counts) |
| M6_Fig17b_tests.png | Tests M6-T3 and M6-T4 (view accuracy) |
| M6_Fig17c_tests.png | Test M6-T5 (three valid SP 2 runs) |
| M6_Fig17d_tests.png | Tests M6-T6 (invalid input) and M6-T7 (projects by status) |
| M6_Fig17e_tests.png | Test M6-T2 (suspended freelancer blocked) |
| M6_Fig18_UI_suspended_admin.png | Suspended admin refused at sign-in |
| M6_Fig19_combined_ERD.png | Combined ER diagram, all 16 entities (rendered from `docs/member6/combined_erd.md`) |
| M6_Fig20_database_diagram.png | Implemented database diagram, generated from the live schema (`docs/member6/database_diagram.md`) |
| M6_Fig21_GitHub_commit_history.png | Commit history of `member6-sql-and-fixes`, opened logged-out on 6 Dec 2026 (shows the repository is public) |
