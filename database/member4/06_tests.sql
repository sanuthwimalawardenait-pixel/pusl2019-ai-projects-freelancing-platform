USE ai_freelance_platform;

CALL sp_create_project(1, 'Test valid project', 'Valid desc', 1000.00, DATE_ADD(CURDATE(), INTERVAL 30 DAY), @new_id);
SELECT @new_id;

CALL sp_create_project(9999, 'X', 'Y', 1000.00, DATE_ADD(CURDATE(), INTERVAL 30 DAY), @x);

CALL sp_create_project(1, 'X', 'Y', 0.00, DATE_ADD(CURDATE(), INTERVAL 30 DAY), @x);

CALL sp_create_project(1, 'X', 'Y', 1000.00, DATE_SUB(CURDATE(), INTERVAL 1 DAY), @x);

INSERT INTO Project_Requirement (project_id, skill_id, service_id, minimum_level)
VALUES (1, 3, NULL, 'Intermediate'), (1, NULL, 3, 'Intermediate');

SELECT * FROM Project_Requirement WHERE project_id = 1;

INSERT INTO Proposal (project_id, freelancer_id, cover_letter, proposed_amount, estimated_days)
VALUES (5, 6, 'X', 100, 10);

INSERT INTO Proposal (project_id, freelancer_id, cover_letter, proposed_amount, estimated_days)
VALUES (5, 2, 'Fine', 2000.00, 30);

INSERT INTO Proposal (project_id, freelancer_id, cover_letter, proposed_amount, estimated_days)
VALUES (5, 2, 'Dup', 2000.00, 30);

SELECT proposal_id FROM Proposal WHERE project_id = 5 AND freelancer_id = 2;

INSERT INTO Project_Assignment
  (project_id, freelancer_id, proposal_id, agreed_amount, start_date, end_date)
VALUES (5, 2, 27, 2000.00, '2027-01-01', '2027-02-15');

SELECT status FROM Project WHERE project_id = 5;

SELECT proposal_id, status FROM Proposal WHERE project_id = 5;

INSERT INTO Proposal (project_id, freelancer_id, cover_letter, proposed_amount, estimated_days)
VALUES (2, 4, 'late', 1000, 10);

UPDATE Project SET status = 'Open' WHERE project_id = 4;

INSERT INTO Proposal (project_id, freelancer_id, cover_letter, proposed_amount, estimated_days)
VALUES (1, 6, 'X', 1000, 10);

CALL sp_create_project(4, 'X', 'Y', 1000.00, DATE_ADD(CURDATE(), INTERVAL 30 DAY), @x);

START TRANSACTION;
  INSERT INTO Project_Assignment
    (project_id, freelancer_id, proposal_id, agreed_amount, start_date, end_date)
  VALUES (7, 2, 14, 3100.00, '2027-01-01', '2027-02-15');
COMMIT;

SELECT status FROM Project WHERE project_id = 7;
-- M4-T13: CHECK constraint chk_deadline (deadline_date >= posted_date) tested directly, not through the procedure.
-- Expected: rejected with a CHECK constraint error.
INSERT INTO Project (client_id, title, description, budget, posted_date, deadline_date, status)
VALUES (1, 'X', 'Y', 1000.00, '2026-12-10', '2026-12-01', 'Open');
