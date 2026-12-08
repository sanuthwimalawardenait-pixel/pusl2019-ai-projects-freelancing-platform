# Member 1 screenshots

Taken by Member 6 (Sanuth) on 8 Dec 2026 for Member 1 (Shenal), from a MySQL 8.0 database loaded from `database/full_install.sql`. SQL figures are live `mysql` output; UI figures are the Member 1 Flask app (`application/member1`) running against the same database.

| File | Shows |
|---|---|
| M1_Fig01_create_freelancer.png | `SHOW CREATE TABLE freelancer` |
| M1_Fig02_create_freelancer_profile.png | `SHOW CREATE TABLE freelancer_profile` |
| M1_Fig03_constraints.png | Primary, unique, foreign key and CHECK constraints of both tables |
| M1_Fig04_freelancer_data.png | The 12 sample freelancers |
| M1_Fig05_profile_data.png | The 12 sample profiles |
| M1_Fig06_tests.png | `02_freelancer_tests.sql`: M1-T1 to M1-T8, all PASS, rolled back |
| M1_Fig07_UI_register.png | Registration form |
| M1_Fig08_UI_registered.png | Account created, back on the login page |
| M1_Fig09_UI_duplicate_email.png | Same email registered again is rejected |
| M1_Fig10_UI_login_wrong_password.png | Wrong password |
| M1_Fig11_UI_dashboard.png | Dashboard with the average client rating |
| M1_Fig12_UI_profile.png | Profile page |
| M1_Fig13_UI_profile_saved.png | Profile updated |
| M1_Fig14_UI_profile_invalid_rate.png | Negative hourly rate rejected |
| M1_Fig15_UI_suspended_login.png | Suspended freelancer refused at login (set back to Active afterwards) |
