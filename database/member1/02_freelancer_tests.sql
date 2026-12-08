-- Tests for Member 1's freelancer tables. Written by Member 6 (Sanuth), 7 Dec 2026, from the
-- test list in the Member 1 guide. Drafted with AI assistance (Claude, Anthropic);
-- run and checked by Member 6 on a database built from database/full_install.sql.
--
-- Tests the freelancer tables from 01_freelancer_schema_and_data.sql against the test list in
-- the Member 1 guide (M1-T1 to M1-T8, database side). Every test prints expected vs actual and a
-- PASS/FAIL column. All changes run inside one transaction that is rolled back at the end,
-- so the shared data is not changed.

USE ai_freelance_platform;

DROP PROCEDURE IF EXISTS m1_try;
DELIMITER //
-- Runs one statement that must be rejected and reports the database's error message.
CREATE PROCEDURE m1_try(IN p_test VARCHAR(10), IN p_expected VARCHAR(100), IN p_sql TEXT)
BEGIN
  DECLARE v_msg TEXT DEFAULT NULL;
  BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION GET DIAGNOSTICS CONDITION 1 v_msg = MESSAGE_TEXT;
    SET @m1_sql = p_sql;
    PREPARE m1_stmt FROM @m1_sql;
    EXECUTE m1_stmt;
  END;
  SELECT p_test AS test, p_expected AS expected, COALESCE(v_msg, '(accepted)') AS actual,
         IF(v_msg IS NULL, 'FAIL (was accepted)', 'PASS (rejected as expected)') AS result;
END//
DELIMITER ;

START TRANSACTION;

-- M1-T1 Register a valid freelancer: the row is created with the defaults.
INSERT INTO freelancer (first_name, last_name, email, password_hash, phone, country)
VALUES ('Test', 'Freelancer', 'm1.test@example.lk', '$2y$12$examplehashexamplehashexamplehashexamplehashexample', '0711234567', 'Sri Lanka');
SELECT 'M1-T1' AS test, 'one new row, status Active, full_name filled' AS expected,
       CONCAT(COUNT(*), ' row, ', MAX(account_status), ', ', MAX(full_name)) AS actual,
       IF(COUNT(*) = 1 AND MAX(account_status) = 'Active' AND MAX(full_name) = 'Test Freelancer', 'PASS', 'FAIL') AS result
FROM freelancer WHERE email = 'm1.test@example.lk';

-- M1-T2 Duplicate email is rejected.
CALL m1_try('M1-T2', 'duplicate email rejected (uq_freelancer_email)',
  "INSERT INTO freelancer (first_name, last_name, email, password_hash) VALUES ('Copy', 'User', 'john@gmail.com', 'x')");

-- M1-T3 Missing required field (first name) is rejected.
CALL m1_try('M1-T3', 'NULL first_name rejected (NOT NULL)',
  "INSERT INTO freelancer (first_name, last_name, email, password_hash) VALUES (NULL, 'User', 'm1.null@example.lk', 'x')");

-- M1-T4 Login lookup: the app finds one account by email and reads its hash and status.
-- (The password itself is checked by the application with bcrypt, not in SQL.)
SELECT 'M1-T4' AS test, 'exactly one account for john@gmail.com, with a hash' AS expected,
       CONCAT(COUNT(*), ' row, status ', MAX(account_status)) AS actual,
       IF(COUNT(*) = 1 AND MAX(password_hash) LIKE '$2%', 'PASS', 'FAIL') AS result
FROM freelancer WHERE email = 'john@gmail.com';

-- M1-T5 Edit profile: headline and hourly rate are updated.
UPDATE freelancer_profile SET headline = 'Senior Web Developer', hourly_rate = 27.50 WHERE freelancer_id = 1;
SELECT 'M1-T5' AS test, 'headline and rate updated' AS expected,
       CONCAT(headline, ', ', hourly_rate) AS actual,
       IF(headline = 'Senior Web Developer' AND hourly_rate = 27.50, 'PASS', 'FAIL') AS result
FROM freelancer_profile WHERE freelancer_id = 1;

-- M1-T6 Invalid values are rejected by CHECK constraints.
CALL m1_try('M1-T6a', 'hourly_rate -5 rejected (chk_profile_hourly_rate)',
  "UPDATE freelancer_profile SET hourly_rate = -5 WHERE freelancer_id = 1");
CALL m1_try('M1-T6b', 'years_experience -1 rejected (chk_profile_experience)',
  "UPDATE freelancer_profile SET years_experience = -1 WHERE freelancer_id = 1");
CALL m1_try('M1-T6c', 'availability Holiday rejected (chk_profile_availability)',
  "UPDATE freelancer_profile SET availability_status = 'Holiday' WHERE freelancer_id = 1");
CALL m1_try('M1-T6d', 'account_status Banned rejected (chk_freelancer_status)',
  "UPDATE freelancer SET account_status = 'Banned' WHERE freelancer_id = 1");
CALL m1_try('M1-T6e', 'second profile for freelancer 1 rejected (1:1, uq_freelancer_profile_owner)',
  "INSERT INTO freelancer_profile (freelancer_id, headline) VALUES (1, 'Second profile')");
CALL m1_try('M1-T6f', 'profile for freelancer 9999 rejected (fk_profile_freelancer)',
  "INSERT INTO freelancer_profile (freelancer_id, headline) VALUES (9999, 'No owner')");
CALL m1_try('M1-T6g', 'email without @ rejected (chk_freelancer_email)',
  "UPDATE freelancer SET email = 'john.gmail.com' WHERE freelancer_id = 1");

-- M1-T7 A Suspended freelancer cannot submit a proposal (Member 4's trg_proposal_guard).
UPDATE freelancer SET account_status = 'Suspended' WHERE freelancer_id = 1;
SET @open_project = (SELECT MIN(project_id) FROM Project WHERE status = 'Open');
CALL m1_try('M1-T7', 'proposal from suspended freelancer 1 rejected',
  "INSERT INTO Proposal (project_id, freelancer_id, cover_letter, proposed_amount, estimated_days) VALUES (@open_project, 1, 'Test', 1000.00, 10)");

-- M1-T8 Sample data: at least 10 rows per table (brief requirement).
SELECT 'M1-T8' AS test, 'freelancer >= 10 and freelancer_profile >= 10 (before this test''s insert)' AS expected,
       CONCAT((SELECT COUNT(*) FROM freelancer WHERE email <> 'm1.test@example.lk'), ' freelancers, ',
              (SELECT COUNT(*) FROM freelancer_profile), ' profiles') AS actual,
       IF((SELECT COUNT(*) FROM freelancer WHERE email <> 'm1.test@example.lk') >= 10
          AND (SELECT COUNT(*) FROM freelancer_profile) >= 10, 'PASS', 'FAIL') AS result;

ROLLBACK;
DEALLOCATE PREPARE m1_stmt;
DROP PROCEDURE m1_try;

-- Check: nothing was saved.
SELECT COUNT(*) AS test_rows_left FROM freelancer WHERE email = 'm1.test@example.lk';
SELECT account_status AS freelancer_1_status FROM freelancer WHERE freelancer_id = 1;
