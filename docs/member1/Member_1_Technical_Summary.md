# Member 1 Technical Summary: Freelancer Management

PUSL2019 Coursework C1 | AI Projects and Services Freelancing Platform
Member: Shenal | Database: `ai_freelance_platform` (MySQL 8.0)

**Who wrote what.** Shenal designed the two tables, their constraints and the sample data (SQL Server script `SQLQuery1.sql`), wrote the PHP pages (register, login, dashboard, profile view and edit, logout) and later his own MySQL version of the tables (`schema_member1_mysql.sql`). Because of the deadline, Member 6 (Sanuth) converted the SQL to the shared MySQL database, ported the PHP pages to Flask so they run in the combined app, wrote the test script, took the screenshots and wrote this summary from Shenal's files. Shenal should read it and correct anything that does not match his design.

Screenshots are in `screenshots/member1/`; its README lists each one.

## 1. Module introduction

The Freelancer Management module creates the supply side of the platform. It stores the people who offer AI work and the public profile clients see. Every other freelancer feature depends on it: Member 3 links skills and services to `freelancer_id`, Member 4 links proposals and assignments to it, Member 5's rating function averages reviews for it, and Member 6's admin pages suspend or reactivate it.

## 2. Features implemented

- Freelancer registration with validation (names, email format, password length, phone and country length). Duplicate emails are rejected with a clear message.
- The account and an empty profile are created in one transaction, so there is never an account without a profile.
- Login and logout with bcrypt-hashed passwords and sessions. Suspended or Inactive accounts are refused.
- Dashboard: account, experience, availability, number of platform profiles and the average client rating (from Member 5's `fn_freelancer_average_rating`).
- Profile view and edit: headline, biography, years of experience, hourly rate, portfolio and availability.
- CSRF tokens on every form.

## 3. Entities and tables created

Two tables: `freelancer` (the account) and `freelancer_profile` (the public profile). They are separate because the account holds sign-in data that clients must never see, while the profile is shown to clients and changes often.

## 4. Attributes, data types and constraints

**freelancer**

| Column | Type | Constraints |
|---|---|---|
| `freelancer_id` | INT | PRIMARY KEY, AUTO_INCREMENT |
| `first_name`, `last_name` | VARCHAR(50) | NOT NULL |
| `full_name` | VARCHAR(101) | generated, stored: first_name + ' ' + last_name |
| `email` | VARCHAR(100) | NOT NULL, UNIQUE (`uq_freelancer_email`), CHECK format (`chk_freelancer_email`) |
| `password_hash` | VARCHAR(255) | NOT NULL (bcrypt) |
| `phone` | VARCHAR(20) | NULL |
| `country` | VARCHAR(50) | NULL |
| `registration_date` | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |
| `account_status` | VARCHAR(20) | NOT NULL, DEFAULT 'Active', CHECK IN ('Active','Suspended','Inactive') |

**freelancer_profile**

| Column | Type | Constraints |
|---|---|---|
| `profile_id` | INT | PRIMARY KEY, AUTO_INCREMENT |
| `freelancer_id` | INT | NOT NULL, UNIQUE (`uq_freelancer_profile_owner`), FK to freelancer ON DELETE CASCADE |
| `headline` | VARCHAR(150) | NOT NULL |
| `biography` | TEXT | NULL |
| `years_experience` | INT | NOT NULL, DEFAULT 0, CHECK >= 0 |
| `hourly_rate` | DECIMAL(10,2) | NOT NULL, DEFAULT 0.00, CHECK >= 0 |
| `portfolio_details` | TEXT | NULL |
| `availability_status` | VARCHAR(20) | NOT NULL, DEFAULT 'Available', CHECK IN ('Available','Busy','Unavailable') |

## 5. Relationships and foreign keys

- Freelancer has Freelancer_Profile, 1:1. `freelancer_profile.freelancer_id` is a foreign key and UNIQUE, so a freelancer has at most one profile. ON DELETE CASCADE removes the profile with the account.
- Other modules reference `freelancer.freelancer_id`: `freelancer_skill` and `freelancer_service` (Member 3), `Proposal` and `Project_Assignment` (Member 4).

## 6. Assumptions

1. Each freelancer has exactly one profile, created with the account.
2. Email is the sign-in name, so it is unique and must look like name@domain.ext.
3. Only Active freelancers can sign in. Admins (Member 6) set Suspended or Inactive.
4. Passwords are stored only as bcrypt hashes.
5. Hourly rates are in Sri Lankan Rupees and cannot be negative.
6. Skills and services are not stored in the profile; they come from Member 3's catalogue.

## 7. Relational mapping

- Strong entity Freelancer becomes `freelancer(freelancer_id, first_name, last_name, full_name, email, password_hash, phone, country, registration_date, account_status)`.
- Entity Freelancer_Profile becomes `freelancer_profile(profile_id, freelancer_id*, headline, biography, years_experience, hourly_rate, portfolio_details, availability_status)`.
- The 1:1 relationship is mapped by putting the foreign key on the profile side and making it UNIQUE.

## 8. Normalization up to 3NF

- **1NF:** every column holds one value. Skills are not a comma list in the profile; they are rows in Member 3's `freelancer_skill`.
- **2NF:** both tables have single-column primary keys, so there are no partial dependencies.
- **3NF:** no non-key column depends on another non-key column. Profile details depend only on `profile_id` (and on `freelancer_id`, which is a candidate key). `full_name` is a generated column calculated from first and last name, kept for display. MySQL keeps it in step, so it cannot become inconsistent.

## 9. Data dictionary

The tables in section 4 are the data dictionary for this module. The group data dictionary in the final report lists the same columns with descriptions.

## 10. SQL code and screenshots

- `database/member1/01_freelancer_schema_and_data.sql`: CREATE TABLE for both tables and the sample data. Loaded first by `database/full_install.sql`.
- `database/member1/02_freelancer_tests.sql`: tests M1-T1 to M1-T8, run in a transaction that is rolled back.
- Fig01 and Fig02: `SHOW CREATE TABLE` for each table. Fig03: every key and CHECK constraint of the two tables.

## 11. Sample data screenshots

12 freelancers and 12 profiles (Fig04, Fig05). Freelancers 11 and 12 were added so Member 3's catalogue data, which links to ids 1 to 12, loads.

## 12. UI screenshots

Fig07 registration form, Fig08 account created, Fig09 duplicate email rejected, Fig10 wrong password, Fig11 dashboard with the average rating, Fig12 profile page, Fig13 profile saved, Fig14 negative rate rejected, Fig15 suspended account refused at login.

## 13. Test cases and actual results

| Test | What | Expected | Actual |
|---|---|---|---|
| M1-T1 | Register a valid freelancer | One row, status Active, full_name filled | 1 row, Active, "Test Freelancer". PASS |
| M1-T2 | Duplicate email | Rejected | Duplicate entry for `uq_freelancer_email`. PASS |
| M1-T3 | Missing first name | Rejected | Column 'first_name' cannot be null. PASS |
| M1-T4 | Login lookup by email | One account with a hash | 1 row, status Active. PASS |
| M1-T5 | Edit profile | Headline and rate updated | "Senior Web Developer, 27.50". PASS |
| M1-T6a–g | Bad values: rate -5, experience -1, availability "Holiday", status "Banned", second profile, profile for freelancer 9999, email without @ | All rejected | Each rejected by its CHECK, UNIQUE or FK constraint. PASS |
| M1-T7 | Suspended freelancer sends a proposal | Rejected | "Freelancer account is not Active" (Member 4's trigger). PASS |
| M1-T8 | Sample data | At least 10 rows per table | 12 freelancers, 12 profiles. PASS |
| UI | Register, duplicate, wrong password, dashboard, profile edit, negative rate, suspended login | As in section 12 | All behave as expected (Fig07–Fig15) |

The combined-app check (`application/integrated/check_integrated.py`) also signs in as a freelancer and opens the dashboard and profile.

## 14. Individual contribution

- **Shenal:** table design, constraints and sample data (SQL Server); the PHP freelancer pages; his MySQL version of the tables, including the email format check.
- **Member 6 (Sanuth), integration:** MySQL conversion for the shared database, freelancers 11 and 12, the Flask port of the PHP pages, the test script, the screenshots and this summary.

## 15. Relevant references and AI use

- MySQL 8.0 Reference Manual: CREATE TABLE, CHECK constraints, generated columns. Oracle. Available at: https://dev.mysql.com/doc/refman/8.0/en/
- Flask 3 documentation. Pallets. Available at: https://flask.palletsprojects.com/
- PHP manual: `password_hash` and `password_verify`. Available at: https://www.php.net/manual/en/

**AI use (for the Generative AI Declaration):** Member 6 used Claude (Anthropic) on 7–8 Dec 2026 to help convert the SQL to MySQL, port the PHP pages to Flask, write the test script, make the screenshots and draft this summary. Each AI-assisted file says so in its header. Shenal also used Claude (Anthropic) while writing his own SQL and PHP pages.
