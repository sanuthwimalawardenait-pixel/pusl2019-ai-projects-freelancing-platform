-- PUSL2019 Coursework C1 - Member 5: Payment and Review Management
-- LOCAL TEST ONLY - adds 3 more Completed assignments to the MOCK Project_Assignment table
--
-- WHY: Reviews are allowed only for Completed assignments, and each Completed assignment gets
-- 2 reviews (Client + Freelancer). Member 4's sample data has only 2 Completed assignments
-- (3 and 9), which gives 4 review rows. 10 review rows need 5 Completed assignments.
--
-- WARNING: Run this ONLY on the separate local test database, right after
-- 00_Mock_Project_Assignment_TESTING_ONLY.sql. NEVER run it on the shared group database.
-- On the group database, extra Completed assignments must come from Umal (Member 4)
-- with the group's agreement.
--
-- Rows 11, 12, 13 are invented test rows. Their project_id and proposal_id values are
-- placeholders that do not exist in the real group tables.

USE ai_freelance_platform;

INSERT INTO Project_Assignment
(assignment_id, project_id, freelancer_id, proposal_id, agreed_amount, start_date, end_date, assignment_status)
VALUES
(11, 16, 2, 27, 2500.00, '2026-10-01', '2026-11-15', 'Completed'),
(12, 17, 4, 28, 3600.00, '2026-10-05', '2026-11-20', 'Completed'),
(13, 18, 5, 29, 1900.00, '2026-10-10', '2026-11-25', 'Completed');
