# Member 3: AI Skills and Services Management (database)

Tables owned: `ai_category`, `ai_skill`, `ai_service`, `freelancer_skill` (junction), `freelancer_service` (junction).
Dialect: MySQL / MariaDB (tested on MariaDB 10.11 via XAMPP). Database name: `ai_freelance_platform`.

## Files

| File | Purpose |
| --- | --- |
| `03_m3_catalogue_schema.sql` | CREATE TABLE for the 5 tables, with named PK, FK, UNIQUE and CHECK constraints |
| `03_m3_catalogue_data.sql` | Sample data: 10 categories, 20 skills, 14 services, 36 skill links, 20 service links |
| `03_m3_test_queries.sql` | Report queries Q1 to Q9 (row counts, skills per freelancer, ALL-skills search, constraint list, ...) |
| `03_m3_procedure_optional.sql` | **Optional extra** (not a required Member 3 object): stored procedure `sp_find_freelancers_by_skill(skill_id, min_level)`, used for screenshot Fig13 |
| `03_m3_constraint_tests.sql` | CT1 to CT12. Every statement is expected to FAIL; each failure proves a constraint works |
| `test_only/00_freelancer_placeholder_TEST_ONLY.sql` | **TEST-ONLY.** Minimal `freelancer` table with 12 rows so the junction tables can be tested before Member 1's table is merged. Not part of the final database |

## Run order (for testing)

1. `test_only/00_freelancer_placeholder_TEST_ONLY.sql` (skip this once Member 1's freelancer script exists and run theirs instead)
2. `03_m3_catalogue_schema.sql`
3. `03_m3_catalogue_data.sql`
4. (optional) `03_m3_procedure_optional.sql`
5. `03_m3_test_queries.sql` and `03_m3_constraint_tests.sql` (run the constraint tests one statement at a time)

## Web pages

The Flask pages that use these tables (catalogue, my skills, my services, search, admin) are in
`application/member3/`. See its README to run them.

## Dependencies on other members

- Member 1: only `freelancer.freelancer_id INT` is referenced (FKs from both junction tables, ON DELETE CASCADE).
- Member 4: `Project_Requirement.skill_id` / `service_id` reference `ai_skill` / `ai_service` (done in `database/member4/01_ddl.sql`). Requirement drop-downs should list only active items (`WHERE is_active = 1`).

## Rules

- Catalogue items that are in use cannot be deleted (ON DELETE RESTRICT); admins set `is_active = 0` instead.
- Deleting a freelancer deletes their skill and service links (ON DELETE CASCADE).
- Proficiency: Beginner, Intermediate, Advanced, Expert. Money: DECIMAL(10,2) in LKR.
