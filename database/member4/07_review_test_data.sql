USE ai_freelance_platform;

-- OPTIONAL integration data for Member 5's review tests.
-- Run AFTER 05_sample_data.sql. It makes assignments 1, 4 and 7 (projects 2, 6 and 12) Completed,
-- so there are 5 Completed assignments in total (3, 9, 1, 4, 7).
-- Each Completed assignment can take one Client review and one Freelancer review (10 reviews).
-- The projects follow the allowed path Assigned -> In Progress -> Completed.

UPDATE Project SET status = 'In Progress' WHERE project_id IN (2, 6, 12) AND status = 'Assigned';
UPDATE Project SET status = 'Completed'   WHERE project_id IN (2, 6, 12) AND status = 'In Progress';

UPDATE Project_Assignment
   SET assignment_status = 'Completed', start_date = '2026-11-12', end_date = '2026-12-03'
 WHERE assignment_id IN (1, 4, 7);
