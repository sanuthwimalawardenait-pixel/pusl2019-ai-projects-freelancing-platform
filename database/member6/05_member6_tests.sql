-- Member 6 tests (M6-T1 to M6-T8 from the Member 6 guide) - MySQL/MariaDB
-- Prepared by Sanuth (Member 6). Run on a DISPOSABLE copy of the combined
-- database after full_install.sql: M6-T2 changes a freelancer's status and
-- puts it back, everything else only reads.
-- Drafted with AI assistance (Claude, Anthropic, 6 Dec 2026); reviewed and run by Member 6.
--
-- Every check prints expected vs actual and a result column (PASS/FAIL), so a
-- single screenshot per test is the evidence. Invalid-input tests go through a
-- small helper procedure that catches the error, so the script never stops.

USE ai_freelance_platform;

DROP PROCEDURE IF EXISTS m6_try_report;
DELIMITER $$
-- Runs sp_generate_report and, if it raises an error, returns the error text instead.
CREATE PROCEDURE m6_try_report(IN p_type VARCHAR(20), IN p_start DATE, IN p_end DATE, IN p_status VARCHAR(20))
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        GET DIAGNOSTICS CONDITION 1 @m6_error = MESSAGE_TEXT;
        SELECT CONCAT_WS(' | ', p_type, p_start, p_end, p_status) AS input,
               @m6_error AS rejected_with,
               'PASS (rejected as expected)' AS result;
    END;
    CALL sp_generate_report(p_type, p_start, p_end, p_status);
    SELECT CONCAT_WS(' | ', p_type, p_start, p_end, p_status) AS input,
           'FAIL: procedure accepted invalid input' AS result;
END$$
DELIMITER ;

-- ---------------------------------------------------------------------
-- M6-T8  Combined script run: every foreign key in the schema, so the
-- report can show the whole database is linked (run after full_install.sql).
-- ---------------------------------------------------------------------
SELECT table_name, constraint_name, referenced_table_name
FROM information_schema.referential_constraints
WHERE constraint_schema = DATABASE()
ORDER BY table_name, constraint_name;

-- ---------------------------------------------------------------------
-- M6-T1  Dashboard counts: the same COUNT(*) queries the dashboard uses.
-- Compare these numbers with the dashboard screenshot.
-- ---------------------------------------------------------------------
SELECT
    (SELECT COUNT(*) FROM freelancer)         AS freelancers,
    (SELECT COUNT(*) FROM client)             AS clients,
    (SELECT COUNT(*) FROM Project)            AS projects,
    (SELECT COUNT(*) FROM Proposal)           AS proposals,
    (SELECT COUNT(*) FROM Project_Assignment) AS assignments,
    (SELECT COUNT(*) FROM Payment)            AS payments,
    (SELECT COALESCE(SUM(amount_paid), 0) FROM Payment WHERE payment_status = 'Completed') AS completed_payment_total;

-- ---------------------------------------------------------------------
-- M6-T3  View 1 accuracy: recompute two freelancers by hand from the base
-- tables (the two with the most assignments) and compare with the view.
-- ---------------------------------------------------------------------
SELECT
    v.freelancer_id,
    v.proposal_count,
    (SELECT COUNT(*) FROM Proposal pr WHERE pr.freelancer_id = v.freelancer_id) AS manual_proposals,
    v.assignment_count,
    (SELECT COUNT(*) FROM Project_Assignment pa WHERE pa.freelancer_id = v.freelancer_id) AS manual_assignments,
    v.total_agreed_amount,
    (SELECT COALESCE(SUM(agreed_amount), 0) FROM Project_Assignment pa WHERE pa.freelancer_id = v.freelancer_id) AS manual_agreed,
    v.average_client_rating,
    fn_freelancer_average_rating(v.freelancer_id) AS member5_udf_rating,
    CASE WHEN v.proposal_count = (SELECT COUNT(*) FROM Proposal pr WHERE pr.freelancer_id = v.freelancer_id)
          AND v.assignment_count = (SELECT COUNT(*) FROM Project_Assignment pa WHERE pa.freelancer_id = v.freelancer_id)
          AND v.total_agreed_amount = (SELECT COALESCE(SUM(agreed_amount), 0) FROM Project_Assignment pa WHERE pa.freelancer_id = v.freelancer_id)
          AND COALESCE(v.average_client_rating, 0) = fn_freelancer_average_rating(v.freelancer_id)
         THEN 'PASS' ELSE 'FAIL' END AS result
FROM vw_freelancer_project_summary v
ORDER BY v.assignment_count DESC, v.freelancer_id
LIMIT 2;

-- ---------------------------------------------------------------------
-- M6-T4  View 2 accuracy: projects with partial payments. Manual total is
-- the sum of that assignment's Completed Payment rows.
-- ---------------------------------------------------------------------
SELECT
    v.project_id,
    v.agreed_amount,
    v.total_paid,
    (SELECT COALESCE(SUM(amount_paid), 0) FROM Payment pay
      WHERE pay.assignment_id = v.assignment_id AND pay.payment_status = 'Completed') AS manual_paid,
    v.outstanding_amount,
    v.agreed_amount - (SELECT COALESCE(SUM(amount_paid), 0) FROM Payment pay
      WHERE pay.assignment_id = v.assignment_id AND pay.payment_status = 'Completed') AS manual_outstanding,
    v.payment_progress_status,
    CASE WHEN v.total_paid = (SELECT COALESCE(SUM(amount_paid), 0) FROM Payment pay
                               WHERE pay.assignment_id = v.assignment_id AND pay.payment_status = 'Completed')
          AND v.outstanding_amount = v.agreed_amount - v.total_paid
         THEN 'PASS' ELSE 'FAIL' END AS result
FROM vw_project_payment_summary v
WHERE v.payment_progress_status = 'Partially Paid'
ORDER BY v.project_id
LIMIT 3;

-- ---------------------------------------------------------------------
-- M6-T5  Stored Procedure 2, three valid runs with different parameters.
-- ---------------------------------------------------------------------
CALL sp_generate_report('PROJECTS', NULL, NULL, 'Completed');
CALL sp_generate_report('PAYMENTS', '2026-01-01', '2026-12-31', 'Completed');
CALL sp_generate_report('FREELANCERS', NULL, NULL, NULL);

-- ---------------------------------------------------------------------
-- M6-T6  Stored Procedure 2, no data and invalid input.
-- ---------------------------------------------------------------------
-- No data: a future date range returns an empty result set, not an error.
CALL sp_generate_report('PAYMENTS', '2030-01-01', '2030-12-31', NULL);
-- Invalid inputs: each one must be rejected with a clear message.
CALL m6_try_report('PAYMENTS', '2026-12-31', '2026-01-01', NULL);   -- end before start
CALL m6_try_report('PAYMENTS', NULL, NULL, NULL);                   -- payments need dates
CALL m6_try_report('PROJECTS', NULL, NULL, 'Finished');             -- unknown status
CALL m6_try_report('SALARIES', NULL, NULL, NULL);                   -- unknown report type
CALL m6_try_report('PROJECTS', '2026-01-01', NULL, NULL);           -- only one date

-- ---------------------------------------------------------------------
-- M6-T7  Monitoring filter: projects by status, matching the projects page.
-- ---------------------------------------------------------------------
SELECT status, COUNT(*) AS projects FROM Project GROUP BY status ORDER BY status;

-- ---------------------------------------------------------------------
-- M6-T2  Suspend a freelancer: the admin status update, then Member 4's
-- proposal guard must block that freelancer. The status is restored after.
-- ---------------------------------------------------------------------
SET @m6_freelancer := 12;
SET @m6_old_status := (SELECT account_status FROM freelancer WHERE freelancer_id = @m6_freelancer);
SET @m6_open_project := (SELECT p.project_id FROM Project p
                         WHERE p.status = 'Open'
                           AND NOT EXISTS (SELECT 1 FROM Proposal pr
                                           WHERE pr.project_id = p.project_id
                                             AND pr.freelancer_id = @m6_freelancer)
                         ORDER BY p.project_id LIMIT 1);

UPDATE freelancer SET account_status = 'Suspended' WHERE freelancer_id = @m6_freelancer;

DROP PROCEDURE IF EXISTS m6_try_proposal;
DELIMITER $$
CREATE PROCEDURE m6_try_proposal()
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        GET DIAGNOSTICS CONDITION 1 @m6_error = MESSAGE_TEXT;
        SELECT @m6_freelancer AS freelancer_id, @m6_open_project AS project_id,
               @m6_error AS rejected_with, 'PASS (suspended freelancer blocked)' AS result;
    END;
    INSERT INTO Proposal (project_id, freelancer_id, cover_letter, proposed_amount, estimated_days)
    VALUES (@m6_open_project, @m6_freelancer, 'M6-T2 test proposal', 1000.00, 10);
    -- Reaching this line means the insert was accepted; undo it and report a failure.
    DELETE FROM Proposal WHERE proposal_id = LAST_INSERT_ID();
    SELECT 'FAIL: suspended freelancer could submit a proposal' AS result;
END$$
DELIMITER ;

CALL m6_try_proposal();
UPDATE freelancer SET account_status = @m6_old_status WHERE freelancer_id = @m6_freelancer;
SELECT freelancer_id, account_status AS restored_status FROM freelancer WHERE freelancer_id = @m6_freelancer;

-- Clean up the test helpers so they do not appear in the final schema.
DROP PROCEDURE IF EXISTS m6_try_proposal;
DROP PROCEDURE IF EXISTS m6_try_report;
