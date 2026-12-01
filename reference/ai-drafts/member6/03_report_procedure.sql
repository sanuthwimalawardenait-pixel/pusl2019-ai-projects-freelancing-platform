-- AI-GENERATED REFERENCE DRAFT
-- Member 6: report generation procedure
-- Review table and column names against the group's approved ERD.
-- Assumptions: MySQL/MariaDB; uses views in 02_reporting_views.sql.
-- Report types: PROJECTS, PAYMENTS, FREELANCERS.
-- Dates filter project posted dates, payment dates, or latest freelancer
-- assignment start date, respectively. p_status applies to PROJECTS or
-- PAYMENTS only.

DROP PROCEDURE IF EXISTS sp_generate_report;

DELIMITER $$
CREATE PROCEDURE sp_generate_report (
    IN p_report_type VARCHAR(20),
    IN p_start_date  DATE,
    IN p_end_date    DATE,
    IN p_status      VARCHAR(20)
)
BEGIN
    DECLARE v_report_type VARCHAR(20);

    SET v_report_type = UPPER(TRIM(COALESCE(p_report_type, '')));

    IF v_report_type NOT IN ('PROJECTS', 'PAYMENTS', 'FREELANCERS') THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Report type must be PROJECTS, PAYMENTS, or FREELANCERS';
    END IF;

    IF (p_start_date IS NULL AND p_end_date IS NOT NULL)
       OR (p_start_date IS NOT NULL AND p_end_date IS NULL) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Provide both start date and end date, or leave both empty';
    END IF;

    IF p_start_date IS NOT NULL AND p_start_date > p_end_date THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Start date cannot be after end date';
    END IF;

    IF v_report_type = 'PROJECTS' THEN
        IF p_status IS NOT NULL
           AND p_status NOT IN ('Open', 'Assigned', 'In Progress', 'Completed', 'Cancelled') THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Invalid project status';
        END IF;

        SELECT
            project_id, client_id, title, posted_date, budget,
            project_status, assignment_id, freelancer_id, agreed_amount,
            total_paid, outstanding_amount, payment_progress_status
        FROM vw_project_payment_summary
        WHERE (p_start_date IS NULL OR posted_date BETWEEN p_start_date AND p_end_date)
          AND (p_status IS NULL OR project_status = p_status)
        ORDER BY posted_date, project_id;

    ELSEIF v_report_type = 'PAYMENTS' THEN
        IF p_start_date IS NULL THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Payment reports require a start date and end date';
        END IF;

        IF p_status IS NOT NULL
           AND p_status NOT IN ('Pending', 'Completed', 'Failed', 'Refunded') THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Invalid payment status';
        END IF;

        SELECT
            p.project_id, p.title, pa.assignment_id, pay.payment_id,
            pay.payment_date, pay.amount_paid, pay.payment_status
        FROM Payment AS pay
        JOIN Project_Assignment AS pa
            ON pa.assignment_id = pay.assignment_id
        JOIN Project AS p
            ON p.project_id = pa.project_id
        WHERE pay.payment_date BETWEEN p_start_date AND p_end_date
          AND (p_status IS NULL OR pay.payment_status = p_status)
        ORDER BY pay.payment_date, pay.payment_id;

    ELSE
        IF p_status IS NOT NULL THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Status filter is not used for FREELANCERS reports';
        END IF;

        SELECT
            freelancer_id, proposal_count, assignment_count,
            active_assignment_count, completed_assignment_count,
            total_agreed_amount, average_client_rating,
            client_review_count, latest_assignment_start
        FROM vw_freelancer_project_summary
        WHERE (p_start_date IS NULL OR latest_assignment_start BETWEEN p_start_date AND p_end_date)
        ORDER BY freelancer_id;
    END IF;
END$$
DELIMITER ;
