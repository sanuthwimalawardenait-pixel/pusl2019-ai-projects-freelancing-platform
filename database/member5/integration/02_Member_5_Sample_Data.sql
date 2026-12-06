-- PUSL2019 Coursework C1 - Member 5: Payment and Review Management
-- 02 - SAMPLE PAYMENTS AND REVIEWS BUILT FROM MEMBER 4'S ASSIGNMENTS
--
-- This file uses NO fixed assignment IDs, amounts or odd/even rules. It reads whatever is in
-- Project_Assignment (Member 4's real table, or the test-only mock) and creates demo data:
--   Completed assignment : three Completed payments (40% + 30% + 30%) that add up to exactly
--                          agreed_amount, one Client review and one Freelancer review.
--   The FIRST Completed assignment also gets one Refunded payment (refund example).
--   Active assignment    : one Completed payment (30%) and one Pending payment (20%).
--   The FIRST Active assignment also gets one Failed payment (failed example),
--   and every Cancelled assignment gets one Failed payment.
-- Payment and review dates are never later than today.
-- So no payment can exceed the agreed amount, and reviews exist only for Completed work.
--
-- HOW MANY ROWS YOU GET depends on Member 4's data:
--   reviews  = 2 x (number of Completed assignments)  -> you need at least 5 Completed
--              assignments to reach the 10 review rows the coursework needs;
--   payments = 3 per Completed + 2 per Active + extras listed above.
-- The check at the end of this file tells you if the sample is too small.
--
-- WARNING: this file first DELETES all rows in Payment and Review (demo data only) and sets
-- payment_progress_status back to 'Unpaid' on every assignment before it recalculates it.
-- Only run it when it is OK to reset that data. Run the WHOLE file in one go (temporary table).

-- ************************************************************************************************
-- !!! WARNING - SHARED GROUP DATABASE !!!
-- This file DELETES ALL ROWS in Payment and Review and sets payment_progress_status back to
-- 'Unpaid' on EVERY assignment before recalculating it. Any payment or review typed in by another
-- member is lost. BEFORE running it on the group database: tell the whole group, get a yes,
-- and take a backup (phpMyAdmin > Export) of the Payment, Review and Project_Assignment tables.
-- ************************************************************************************************

-- If the group database has a different name, change this USE line.
USE ai_freelance_platform;

DELETE FROM Review;
DELETE FROM Payment;
ALTER TABLE Review AUTO_INCREMENT = 1;
ALTER TABLE Payment AUTO_INCREMENT = 1;
UPDATE Project_Assignment SET payment_progress_status = 'Unpaid';

-- A copy of the assignments is used so the triggers can update Project_Assignment safely.
-- rn = 1 marks the first assignment (lowest ID) of each status.
DROP TEMPORARY TABLE IF EXISTS tmp_assign;
CREATE TEMPORARY TABLE tmp_assign AS
SELECT assignment_id, agreed_amount, assignment_status,
       COALESCE(start_date, CURRENT_DATE) AS d0,
       ROW_NUMBER() OVER (PARTITION BY assignment_status ORDER BY assignment_id) AS rn
FROM Project_Assignment;

-- Completed assignments: 40% / 30% / rest (the three payments add up to agreed_amount exactly)
INSERT INTO Payment (assignment_id, amount_paid, payment_date, payment_status, payment_method, reference_no)
SELECT assignment_id, ROUND(agreed_amount * 0.4, 2), LEAST(DATE_ADD(d0, INTERVAL 5 DAY), CURRENT_DATE), 'Completed',
       IF(MOD(rn, 2) = 1, 'Bank Transfer', 'Card'),
       CONCAT('PAY-', LPAD(assignment_id, 3, '0'), '-1')
FROM tmp_assign WHERE assignment_status = 'Completed';

INSERT INTO Payment (assignment_id, amount_paid, payment_date, payment_status, payment_method, reference_no)
SELECT assignment_id, ROUND(agreed_amount * 0.3, 2), LEAST(DATE_ADD(d0, INTERVAL 15 DAY), CURRENT_DATE), 'Completed',
       IF(MOD(rn, 2) = 1, 'Card', 'Bank Transfer'),
       CONCAT('PAY-', LPAD(assignment_id, 3, '0'), '-2')
FROM tmp_assign WHERE assignment_status = 'Completed';

INSERT INTO Payment (assignment_id, amount_paid, payment_date, payment_status, payment_method, reference_no)
SELECT assignment_id, agreed_amount - ROUND(agreed_amount * 0.4, 2) - ROUND(agreed_amount * 0.3, 2),
       LEAST(DATE_ADD(d0, INTERVAL 25 DAY), CURRENT_DATE), 'Completed', 'Bank Transfer',
       CONCAT('PAY-', LPAD(assignment_id, 3, '0'), '-3')
FROM tmp_assign WHERE assignment_status = 'Completed';

-- Refund example: one Refunded payment on the first Completed assignment
INSERT INTO Payment (assignment_id, amount_paid, payment_date, payment_status, payment_method, reference_no)
SELECT assignment_id, ROUND(agreed_amount * 0.1, 2), LEAST(DATE_ADD(d0, INTERVAL 27 DAY), CURRENT_DATE), 'Refunded', 'Card',
       CONCAT('PAY-', LPAD(assignment_id, 3, '0'), '-R')
FROM tmp_assign WHERE assignment_status = 'Completed' AND rn = 1;

-- Active assignments: 30% paid, 20% pending
INSERT INTO Payment (assignment_id, amount_paid, payment_date, payment_status, payment_method, reference_no)
SELECT assignment_id, ROUND(agreed_amount * 0.3, 2), LEAST(DATE_ADD(d0, INTERVAL 3 DAY), CURRENT_DATE), 'Completed', 'Bank Transfer',
       CONCAT('PAY-', LPAD(assignment_id, 3, '0'), '-1')
FROM tmp_assign WHERE assignment_status = 'Active';

INSERT INTO Payment (assignment_id, amount_paid, payment_date, payment_status, payment_method, reference_no)
SELECT assignment_id, ROUND(agreed_amount * 0.2, 2), LEAST(DATE_ADD(d0, INTERVAL 10 DAY), CURRENT_DATE), 'Pending', 'Bank Transfer',
       CONCAT('PAY-', LPAD(assignment_id, 3, '0'), '-2')
FROM tmp_assign WHERE assignment_status = 'Active';

-- Failed examples: first Active assignment and every Cancelled assignment
INSERT INTO Payment (assignment_id, amount_paid, payment_date, payment_status, payment_method, reference_no)
SELECT assignment_id, ROUND(agreed_amount * 0.2, 2), LEAST(DATE_ADD(d0, INTERVAL 4 DAY), CURRENT_DATE), 'Failed', 'Card',
       CONCAT('PAY-', LPAD(assignment_id, 3, '0'), '-F')
FROM tmp_assign
WHERE assignment_status = 'Cancelled' OR (assignment_status = 'Active' AND rn = 1);

-- Reviews: only for Completed assignments (the trigger would reject any others)
INSERT INTO Review (assignment_id, reviewer_type, rating, comment_text, review_date)
SELECT assignment_id, 'Client', 3 + MOD(assignment_id DIV 3, 3),
       'Work was delivered as agreed.', LEAST(DATE_ADD(d0, INTERVAL 30 DAY), CURRENT_DATE)
FROM tmp_assign WHERE assignment_status = 'Completed';

INSERT INTO Review (assignment_id, reviewer_type, rating, comment_text, review_date)
SELECT assignment_id, 'Freelancer', 3 + MOD(assignment_id + 1, 3),
       'Client gave clear instructions.', LEAST(DATE_ADD(d0, INTERVAL 30 DAY), CURRENT_DATE)
FROM tmp_assign WHERE assignment_status = 'Completed';

DROP TEMPORARY TABLE IF EXISTS tmp_assign;

-- Final check: is the sample big enough? (needs 10+ rows in each table and a refund example)
SELECT (SELECT COUNT(*) FROM Project_Assignment WHERE assignment_status = 'Completed') AS completed_assignments,
       (SELECT COUNT(*) FROM Payment) AS payment_rows,
       (SELECT COUNT(*) FROM Review) AS review_rows,
       (SELECT COUNT(*) FROM Payment WHERE payment_status = 'Refunded') AS refunded_rows,
       IF((SELECT COUNT(*) FROM Payment) >= 10, 'OK', 'TOO FEW payments: ask Member 4 for more assignments') AS payment_check,
       IF((SELECT COUNT(*) FROM Review) >= 10, 'OK', 'TOO FEW reviews: ask Member 4 for at least 5 Completed assignments') AS review_check,
       IF((SELECT COUNT(*) FROM Payment WHERE payment_status = 'Refunded') >= 1, 'OK', 'NO refund example: needs at least 1 Completed assignment') AS refund_check;
-- END OF FILE 02
