# Member 1: Freelancer Management (Shenal)

| File | What it does |
|---|---|
| `01_freelancer_schema_and_data.sql` | Creates `freelancer` and `freelancer_profile` and loads 12 freelancers with their profiles. Part of `full_install.sql`. |
| `02_freelancer_tests.sql` | Tests M1-T1 to M1-T8 on the database side: a valid registration, duplicate email, missing name, the login lookup, a profile edit, rejected bad values (rate, experience, availability, status, a second profile, a missing freelancer), a suspended freelancer's proposal being blocked, and the sample-data counts. Runs in one transaction and rolls back, so the shared data is not changed. |

Shenal designed the tables, constraints and sample data in SQL Server. Member 6 converted the script to MySQL so it loads with the other members' SQL, and wrote the test script. The freelancer pages are in [application/member1/](../../application/member1/).

Sample accounts use the demo password written in the comment above the sample data in `01_freelancer_schema_and_data.sql`.
