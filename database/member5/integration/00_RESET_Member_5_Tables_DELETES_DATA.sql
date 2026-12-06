-- PUSL2019 Coursework C1 - Member 5: Payment and Review Management
-- OPTIONAL RESET FILE - DELETES ALL DATA in Member 5's Payment and Review tables
--
-- Run this ONLY when both Payment and Review tables already exist and it is OK to lose all their rows.
-- On a first setup, skip this reset and run 01_Member_5_Schema.sql directly.
-- It does NOT touch Project_Assignment (Member 4's table).
-- After it, run 01_Member_5_Schema.sql to create the tables again.

USE ai_freelance_platform;

-- How many rows are about to be deleted (look before you continue):
SELECT 'Payment' AS table_name, COUNT(*) AS rows_that_will_be_deleted FROM Payment
UNION ALL
SELECT 'Review', COUNT(*) FROM Review;

DROP TABLE IF EXISTS Review;
DROP TABLE IF EXISTS Payment;
