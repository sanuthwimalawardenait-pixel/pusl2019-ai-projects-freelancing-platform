USE ai_freelance_platform;

-- Member 6 review support for Member 4.
-- Run after 05_sample_data.sql in a clean Member 4 test database.
-- This test must be rejected: proposal 1 belongs to freelancer 1, but the
-- attempted assignment names freelancer 2. The transaction is rolled back
-- whether the guard rejects it or the test detects an unexpected insert.

DROP PROCEDURE IF EXISTS test_m4_assignment_mismatch;

DELIMITER $$
CREATE PROCEDURE test_m4_assignment_mismatch()
BEGIN
  DECLARE v_rejected TINYINT DEFAULT 0;
  DECLARE CONTINUE HANDLER FOR SQLSTATE '45000'
    SET v_rejected = 1;

  START TRANSACTION;

  INSERT INTO Project_Assignment
    (project_id, freelancer_id, proposal_id, agreed_amount, start_date, end_date)
  VALUES
    (1, 2, 1, 1000.00, '2027-01-01', '2027-02-01');

  ROLLBACK;

  SELECT IF(
    v_rejected = 1,
    'PASS: mismatched project/freelancer proposal was rejected',
    'FAIL: mismatched assignment was accepted'
  ) AS test_result;
END$$
DELIMITER ;

CALL test_m4_assignment_mismatch();
DROP PROCEDURE test_m4_assignment_mismatch;
