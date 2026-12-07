-- Member 6 presentation demo (Sanuth). Read-only: nothing here changes data.
-- Run on the shared database built from database/full_install.sql.
-- Run one STEP at a time while recording (select the block, then run it).
USE ai_freelance_platform;

-- STEP 1 (12:50) Admin table: design and sample data
SHOW CREATE TABLE admin;
SELECT admin_id, full_name, email, admin_role, created_date, account_status FROM admin;

-- STEP 2 (13:25) View 1: one summary row per freelancer
SELECT * FROM vw_freelancer_project_summary ORDER BY freelancer_id;

-- STEP 2b Check view 1 against its base table: freelancer 1's assignments
SELECT freelancer_id, COUNT(*) AS assignments_in_table, SUM(agreed_amount) AS agreed_in_table
FROM Project_Assignment WHERE freelancer_id = 1 GROUP BY freelancer_id;

-- STEP 3 View 2: agreed, paid and outstanding amount per project
SELECT * FROM vw_project_payment_summary ORDER BY project_id;

-- STEP 3b Check view 2 against the Payment table: project 3 (Partially Paid)
SELECT pa.project_id, pa.agreed_amount, SUM(p.amount_paid) AS completed_payments_in_table
FROM Project_Assignment pa JOIN Payment p ON p.assignment_id = pa.assignment_id
WHERE pa.project_id = 3 AND p.payment_status = 'Completed'
GROUP BY pa.project_id, pa.agreed_amount;

-- STEP 4 Stored procedure 2: three report types with parameters
CALL sp_generate_report('PROJECTS', NULL, NULL, 'Completed');
CALL sp_generate_report('PAYMENTS', '2026-01-01', '2026-12-31', 'Completed');
CALL sp_generate_report('FREELANCERS', NULL, NULL, NULL);

-- STEP 5 Stored procedure 2 rejects bad input (this one stops with an error on purpose)
CALL sp_generate_report('PAYMENTS', '2026-12-31', '2026-01-01', NULL);
