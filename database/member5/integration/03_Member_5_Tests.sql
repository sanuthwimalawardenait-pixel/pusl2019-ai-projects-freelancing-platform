-- PUSL2019 Coursework C1 - Member 5: Payment and Review Management
-- 03 - TEST AND EVIDENCE QUERIES (work with Member 4's real assignment IDs and statuses)
--
-- No test uses a fixed assignment number. Each block picks a REAL assignment by its status:
--   a Completed assignment, an Active assignment, a Cancelled assignment, or an ID that does not exist.
-- HOW TO RUN: section A and B run as they are. For sections C and D, remove the leading "-- "
-- from ONE block (all of its lines), run it, screenshot the result, then put the "-- " back.
-- Run all lines of one block together in phpMyAdmin, because the SET line gives the block its ID.
-- Section D uses START TRANSACTION ... ROLLBACK, so it leaves NO change in Member 4's data.
-- Needs at least one Completed, one Active and one Cancelled assignment, and file 02 already run.

-- If the group database has a different name, change this USE line.
USE ai_freelance_platform;

-- ------------------------------------------------------------
-- A. DATA CHECKS (both must return 0 rows)
-- ------------------------------------------------------------
-- A1. Assignments whose Completed payments exceed the agreed amount
SELECT pa.assignment_id, pa.agreed_amount, SUM(p.amount_paid) AS completed_total
FROM Project_Assignment pa
JOIN Payment p ON p.assignment_id = pa.assignment_id AND p.payment_status = 'Completed'
GROUP BY pa.assignment_id, pa.agreed_amount
HAVING SUM(p.amount_paid) > pa.agreed_amount;

-- A2. Reviews written for assignments that are not Completed
SELECT r.review_id, r.assignment_id, pa.assignment_status
FROM Review r
JOIN Project_Assignment pa ON pa.assignment_id = r.assignment_id
WHERE pa.assignment_status <> 'Completed';

-- ------------------------------------------------------------
-- B. NORMAL BEHAVIOUR
-- ------------------------------------------------------------
-- B1. Payment progress per assignment.
--     Expected: Completed -> Paid, Active -> Partially Paid, Cancelled -> Unpaid
--     (for assignments that received sample payments from file 02)
SELECT pa.assignment_id, pa.assignment_status, pa.agreed_amount,
       COALESCE(SUM(CASE WHEN p.payment_status = 'Completed' THEN p.amount_paid END), 0) AS total_paid,
       pa.payment_progress_status
FROM Project_Assignment pa
LEFT JOIN Payment p ON p.assignment_id = pa.assignment_id
GROUP BY pa.assignment_id, pa.assignment_status, pa.agreed_amount, pa.payment_progress_status
ORDER BY pa.assignment_id;

-- B2. Fee UDF. Expected: platform_fee 100.00, freelancer_receives 900.00
SELECT 1000.00 AS payment_amount,
       fn_calculate_platform_fee(1000.00) AS platform_fee,
       1000.00 - fn_calculate_platform_fee(1000.00) AS freelancer_receives;

-- B3. Rating UDF. Expected: udf_result is EQUAL to plain_average (calculated without the UDF)
SET @f = (SELECT freelancer_id FROM Project_Assignment WHERE assignment_status = 'Completed' ORDER BY assignment_id LIMIT 1);
SELECT @f AS freelancer_id, fn_freelancer_average_rating(@f) AS udf_result,
       (SELECT ROUND(AVG(r.rating), 2) FROM Review r JOIN Project_Assignment pa ON pa.assignment_id = r.assignment_id WHERE pa.freelancer_id = @f AND r.reviewer_type = 'Client') AS plain_average;

-- B3b. Rating UDF for a freelancer ID that does not exist. Expected: 0.00
SELECT fn_freelancer_average_rating((SELECT MAX(freelancer_id) + 1000 FROM Project_Assignment)) AS unknown_freelancer_rating;

-- B4. Foreign keys exist. Expected: 2 rows (fk_payment_assignment, fk_review_assignment)
SELECT TABLE_NAME, CONSTRAINT_NAME, REFERENCED_TABLE_NAME
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'ai_freelance_platform'   -- named, not DATABASE(): phpMyAdmin switches to information_schema
  AND CONSTRAINT_NAME IN ('fk_payment_assignment', 'fk_review_assignment');

-- B5. Sample sizes. Expected: payment_rows >= 10, review_rows >= 10, refunded_rows >= 1
SELECT (SELECT COUNT(*) FROM Payment) AS payment_rows, (SELECT COUNT(*) FROM Review) AS review_rows,
       (SELECT COUNT(*) FROM Payment WHERE payment_status = 'Refunded') AS refunded_rows;

-- ------------------------------------------------------------
-- C. TESTS THAT MUST FAIL (remove "-- " from one block, run it, copy the error message)
-- ------------------------------------------------------------
-- [TEST C1] Overpayment on a Completed (fully paid) assignment. Expected: 'Overpayment rejected ...'
-- SET @a = (SELECT MIN(assignment_id) FROM Project_Assignment WHERE assignment_status = 'Completed');
-- INSERT INTO Payment (assignment_id, amount_paid, payment_status) VALUES (@a, 1000.00, 'Completed');

-- [TEST C2] Review on an Active assignment. Expected: 'Review rejected ...'
-- SET @a = (SELECT MIN(assignment_id) FROM Project_Assignment WHERE assignment_status = 'Active');
-- INSERT INTO Review (assignment_id, reviewer_type, rating, comment_text) VALUES (@a, 'Client', 4, 'Test');

-- [TEST C3] Review on a Cancelled assignment. Expected: 'Review rejected ...'
-- SET @a = (SELECT MIN(assignment_id) FROM Project_Assignment WHERE assignment_status = 'Cancelled');
-- INSERT INTO Review (assignment_id, reviewer_type, rating, comment_text) VALUES (@a, 'Client', 4, 'Test');

-- [TEST C4] Review for an assignment ID that does not exist. Expected: 'Review rejected: assignment not found'
-- SET @a = (SELECT MAX(assignment_id) + 1000 FROM Project_Assignment);
-- INSERT INTO Review (assignment_id, reviewer_type, rating, comment_text) VALUES (@a, 'Client', 4, 'Test');

-- [TEST C5] Duplicate Client review on a Completed assignment. Expected: Duplicate entry
-- SET @a = (SELECT MIN(assignment_id) FROM Project_Assignment WHERE assignment_status = 'Completed');
-- INSERT INTO Review (assignment_id, reviewer_type, rating) VALUES (@a, 'Client', 5);

-- [TEST C6] Rating 6. Expected: chk_review_rating failed
-- SET @a = (SELECT MIN(assignment_id) FROM Project_Assignment WHERE assignment_status = 'Completed');
-- INSERT INTO Review (assignment_id, reviewer_type, rating) VALUES (@a, 'Freelancer', 6);

-- [TEST C7] Negative payment. Expected: chk_payment_amount failed
-- SET @a = (SELECT MIN(assignment_id) FROM Project_Assignment WHERE assignment_status = 'Active');
-- INSERT INTO Payment (assignment_id, amount_paid, payment_status) VALUES (@a, -500.00, 'Pending');

-- [TEST C8] Invalid payment status. Expected: chk_payment_status failed
-- SET @a = (SELECT MIN(assignment_id) FROM Project_Assignment WHERE assignment_status = 'Active');
-- INSERT INTO Payment (assignment_id, amount_paid, payment_status) VALUES (@a, 100.00, 'Processing');

-- [TEST C9] Fee UDF with a negative amount. Expected: 'Amount cannot be negative'
-- SELECT fn_calculate_platform_fee(-1.00);

-- ------------------------------------------------------------
-- D. TESTS THAT MUST SUCCEED (each block ends with ROLLBACK, so no data is changed)
-- ------------------------------------------------------------
-- [TEST D1] Valid Completed payment on an Active assignment. Expected: accepted, status Partially Paid
-- START TRANSACTION;
-- SET @a = (SELECT MIN(assignment_id) FROM Project_Assignment WHERE assignment_status = 'Active');
-- INSERT INTO Payment (assignment_id, amount_paid, payment_status, payment_method, reference_no) VALUES (@a, 1.00, 'Completed', 'Card', 'PAY-TEST-1');
-- SELECT assignment_id, payment_progress_status FROM Project_Assignment WHERE assignment_id = @a;
-- ROLLBACK;

-- [TEST D1b] Deleting a Completed payment recalculates payment_progress_status. Expected: Paid before, Partially Paid after the delete, then rolled back
-- START TRANSACTION;
-- SET @a = (SELECT MIN(assignment_id) FROM Project_Assignment WHERE assignment_status = 'Completed');
-- SELECT assignment_id, payment_progress_status AS status_before FROM Project_Assignment WHERE assignment_id = @a;
-- DELETE FROM Payment WHERE assignment_id = @a AND payment_status = 'Completed' ORDER BY payment_id DESC LIMIT 1;
-- SELECT assignment_id, payment_progress_status AS status_after FROM Project_Assignment WHERE assignment_id = @a;
-- ROLLBACK;

-- [TEST D2] Pending payment is not counted. Expected: accepted, status unchanged
-- START TRANSACTION;
-- SET @a = (SELECT MIN(assignment_id) FROM Project_Assignment WHERE assignment_status = 'Active');
-- INSERT INTO Payment (assignment_id, amount_paid, payment_status) VALUES (@a, 1.00, 'Pending');
-- SELECT assignment_id, payment_progress_status FROM Project_Assignment WHERE assignment_id = @a;
-- ROLLBACK;

-- [TEST D3] Reviews are allowed once the assignment is Completed. Expected: a Client and a Freelancer review row appear
-- START TRANSACTION;
-- SET @a = (SELECT MIN(assignment_id) FROM Project_Assignment WHERE assignment_status = 'Active');
-- UPDATE Project_Assignment SET assignment_status = 'Completed' WHERE assignment_id = @a;
-- INSERT INTO Review (assignment_id, reviewer_type, rating, comment_text) VALUES (@a, 'Client', 4, 'Good delivery');
-- INSERT INTO Review (assignment_id, reviewer_type, rating, comment_text) VALUES (@a, 'Freelancer', 5, 'Clear instructions');
-- SELECT review_id, assignment_id, reviewer_type, rating FROM Review WHERE assignment_id = @a;
-- ROLLBACK;

-- END OF FILE 03
