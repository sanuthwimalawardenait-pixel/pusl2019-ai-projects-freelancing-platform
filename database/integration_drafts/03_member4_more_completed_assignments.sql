-- Integration draft by Member 6 (Sanuth), 7 Dec 2026. Drafted with AI assistance (Claude, Anthropic);
-- reviewed and tested by Member 6. NOT Member 4's own file: Member 4 (Umal) to review, and either
-- approve it or move the same change into database/member4/05_sample_data.sql.
--
-- Why: Member 5's reviews are allowed only on Completed assignments, and their sample data writes
-- 2 reviews per Completed assignment. Member 4's sample data has 2 Completed assignments (3 and 9),
-- giving 4 reviews; the brief needs 10+ rows per table. Completing 3 more gives 5 and 10 reviews.
--
-- Run after database/member4/05_sample_data.sql and BEFORE
-- database/member5/integration/02_Member_5_Sample_Data.sql (which builds payments and reviews
-- from the assignment statuses). full_install.sql already runs it in that position.
--
-- Chosen: the three assignments whose projects are furthest along and started earliest:
--   assignment 1 (project 2, Assigned), assignment 2 (project 3, In Progress),
--   assignment 10 (project 15, In Progress).
-- Dates move into the past so the work is finished before it is paid for and reviewed.
USE ai_freelance_platform;

UPDATE Project_Assignment
SET assignment_status = 'Completed',
    start_date = '2026-11-15',
    end_date = '2026-12-05'
WHERE assignment_id IN (1, 2, 10);

-- Member 4's trg_project_status_transition allows Assigned -> In Progress -> Completed, one step at a time.
UPDATE Project SET status = 'In Progress' WHERE project_id = 2 AND status = 'Assigned';
UPDATE Project SET status = 'Completed'   WHERE project_id IN (2, 3, 15) AND status = 'In Progress';

-- Check: expect 5 Completed assignments, each on a Completed project.
SELECT pa.assignment_id, pa.project_id, pa.assignment_status, p.status AS project_status,
       pa.start_date, pa.end_date
FROM Project_Assignment AS pa
JOIN Project AS p ON p.project_id = pa.project_id
WHERE pa.assignment_status = 'Completed'
ORDER BY pa.assignment_id;
