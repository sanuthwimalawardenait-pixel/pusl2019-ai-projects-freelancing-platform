-- PUSL2019 Coursework C1 - Member 5: Payment and Review Management
-- 04 - LIVE PRESENTATION DEMO (about 2 minutes)
--
-- Shows: a partial payment, then the final payment changing the status to Paid, both functions,
-- and a review updating the freelancer's average rating.
-- SAFE ON THE SHARED DATABASE: everything runs inside START TRANSACTION and ends with ROLLBACK,
-- so no payment, review or assignment change is kept.
-- Run it in phpMyAdmin in ONE go (paste the whole file into the SQL tab and press Go). Each step shows
-- its own result box, top to bottom. Needs at least one Active assignment with no payments yet,
-- or (if there is none) any Active assignment.

-- If the group database has a different name, change this USE line.
USE ai_freelance_platform;

START TRANSACTION;

-- Pick an Active assignment (one without Completed payments if there is one)
SET @a = (SELECT pa.assignment_id FROM Project_Assignment pa
          WHERE pa.assignment_status = 'Active'
          ORDER BY (SELECT COALESCE(SUM(p.amount_paid), 0) FROM Payment p
                    WHERE p.assignment_id = pa.assignment_id AND p.payment_status = 'Completed'),
                   pa.assignment_id
          LIMIT 1);
SET @f = (SELECT freelancer_id FROM Project_Assignment WHERE assignment_id = @a);
SET @agreed = (SELECT agreed_amount FROM Project_Assignment WHERE assignment_id = @a);
SET @paid = (SELECT COALESCE(SUM(amount_paid), 0) FROM Payment WHERE assignment_id = @a AND payment_status = 'Completed');

-- STEP 1. Starting point
SELECT 'STEP 1 - start' AS step, assignment_id, agreed_amount, @paid AS completed_paid_so_far, payment_progress_status
FROM Project_Assignment WHERE assignment_id = @a;

-- STEP 2. Partial payment (half of what is still owed) -> status becomes Partially Paid
SET @part = ROUND((@agreed - @paid) / 2, 2);
INSERT INTO Payment (assignment_id, amount_paid, payment_status, payment_method, reference_no)
VALUES (@a, @part, 'Completed', 'Bank Transfer', 'DEMO-PARTIAL');
SELECT 'STEP 2 - partial payment' AS step, @part AS amount_paid_now,
       fn_calculate_platform_fee(@part) AS platform_fee_UDF,
       CAST(@part - fn_calculate_platform_fee(@part) AS DECIMAL(12,2)) AS freelancer_receives,
       payment_progress_status
FROM Project_Assignment WHERE assignment_id = @a;

-- STEP 3. Final payment (the rest) -> trigger changes the status to Paid
SET @rest = @agreed - @paid - @part;
INSERT INTO Payment (assignment_id, amount_paid, payment_status, payment_method, reference_no)
VALUES (@a, @rest, 'Completed', 'Bank Transfer', 'DEMO-FINAL');
SELECT 'STEP 3 - final payment' AS step, @rest AS amount_paid_now,
       fn_calculate_platform_fee(@rest) AS platform_fee_UDF,
       payment_progress_status
FROM Project_Assignment WHERE assignment_id = @a;

-- STEP 4. Average rating BEFORE the new review (rating function)
SELECT 'STEP 4 - rating before' AS step, @f AS freelancer_id, fn_freelancer_average_rating(@f) AS average_rating_UDF;

-- STEP 5. Work is finished, the client writes a 5-star review -> the average rating changes
UPDATE Project_Assignment SET assignment_status = 'Completed' WHERE assignment_id = @a;
INSERT INTO Review (assignment_id, reviewer_type, rating, comment_text)
VALUES (@a, 'Client', 5, 'Demo review: excellent work');
SELECT 'STEP 5 - rating after 5-star review' AS step, @f AS freelancer_id, fn_freelancer_average_rating(@f) AS average_rating_UDF;

-- Undo everything, so the shared data is exactly as before
ROLLBACK;

SELECT 'DONE - demo rolled back, nothing was saved' AS step, payment_progress_status, assignment_status
FROM Project_Assignment WHERE assignment_id = @a;
-- END OF FILE 04
