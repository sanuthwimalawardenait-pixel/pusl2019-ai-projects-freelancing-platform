-- =====================================================================
-- 03_m3_constraint_tests.sql
-- NEGATIVE tests: every statement below is SUPPOSED TO FAIL.
-- Run them one at a time (or: mysql --force < this_file) and screenshot
-- the error message for each. Nothing here changes the data, because
-- every statement is rejected by the database.
-- =====================================================================

USE ai_freelance_platform;

-- CT1 (M3-T2) Duplicate skill for the same freelancer -> composite PK
-- Expected: Duplicate entry '1-1' for key 'PRIMARY'
INSERT INTO freelancer_skill (freelancer_id, skill_id, proficiency_level, years_experience)
VALUES (1, 1, 'Advanced', 3);

-- CT2 (M3-T5) Invalid proficiency level -> CHECK chk_fs_proficiency
-- Expected: CONSTRAINT `chk_fs_proficiency` failed
INSERT INTO freelancer_skill (freelancer_id, skill_id, proficiency_level, years_experience)
VALUES (5, 3, 'Master', 2);

-- CT3 Negative years of experience -> CHECK chk_fs_years
INSERT INTO freelancer_skill (freelancer_id, skill_id, proficiency_level, years_experience)
VALUES (5, 3, 'Beginner', -1);

-- CT4 Skill that does not exist -> FOREIGN KEY fk_fs_skill
-- Expected: Cannot add or update a child row: a foreign key constraint fails
INSERT INTO freelancer_skill (freelancer_id, skill_id, proficiency_level, years_experience)
VALUES (1, 999, 'Beginner', 0);

-- CT5 Freelancer that does not exist -> FOREIGN KEY fk_fs_freelancer
INSERT INTO freelancer_skill (freelancer_id, skill_id, proficiency_level, years_experience)
VALUES (999, 1, 'Beginner', 0);

-- CT6 (M3-T7) Delete a skill that freelancers use -> ON DELETE RESTRICT
-- Expected: Cannot delete or update a parent row: a foreign key constraint fails
DELETE FROM ai_skill WHERE skill_id = 1;

-- CT7 Delete a category that still has skills -> ON DELETE RESTRICT
DELETE FROM ai_category WHERE category_id = 1;

-- CT8 Duplicate skill name -> UNIQUE uq_ai_skill_name
INSERT INTO ai_skill (skill_name, category_id) VALUES ('PyTorch', 2);

-- CT9 Negative service rate -> CHECK chk_fsv_rate
INSERT INTO freelancer_service (freelancer_id, service_id, custom_rate, delivery_days)
VALUES (8, 1, -500.00, 10);

-- CT10 Zero delivery days -> CHECK chk_fsv_days
INSERT INTO freelancer_service (freelancer_id, service_id, custom_rate, delivery_days)
VALUES (8, 1, 50000.00, 0);

-- CT11 Blank category name -> CHECK chk_ai_category_name
INSERT INTO ai_category (category_name) VALUES ('   ');

-- CT12 Missing category for a skill -> NOT NULL
INSERT INTO ai_skill (skill_name, category_id) VALUES ('Graph Neural Networks', NULL);
