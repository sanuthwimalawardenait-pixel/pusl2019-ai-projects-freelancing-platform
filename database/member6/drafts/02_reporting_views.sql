-- MEMBER 6 WORKING DRAFT ONLY — NOT INTEGRATION-TESTED
-- Review table/column names and status values against the final group schema
-- before execution. This draft assumes Freelancer, Proposal, Project,
-- Project_Assignment, Payment, and Review columns that may not yet match the
-- submitted MySQL/MariaDB files. Do not treat it as final SQL.

CREATE OR REPLACE VIEW vw_freelancer_project_summary AS
SELECT
    f.freelancer_id,
    COALESCE(prop.proposal_count, 0) AS proposal_count,
    COALESCE(assigns.assignment_count, 0) AS assignment_count,
    COALESCE(assigns.active_assignment_count, 0) AS active_assignment_count,
    COALESCE(assigns.completed_assignment_count, 0) AS completed_assignment_count,
    COALESCE(assigns.total_agreed_amount, 0.00) AS total_agreed_amount,
    ratings.average_client_rating,
    COALESCE(ratings.client_review_count, 0) AS client_review_count,
    assigns.latest_assignment_start
FROM Freelancer AS f
LEFT JOIN (
    SELECT freelancer_id, COUNT(*) AS proposal_count
    FROM Proposal
    GROUP BY freelancer_id
) AS prop
    ON prop.freelancer_id = f.freelancer_id
LEFT JOIN (
    SELECT
        freelancer_id,
        COUNT(*) AS assignment_count,
        SUM(CASE WHEN assignment_status = 'Active' THEN 1 ELSE 0 END)
            AS active_assignment_count,
        SUM(CASE WHEN assignment_status = 'Completed' THEN 1 ELSE 0 END)
            AS completed_assignment_count,
        SUM(agreed_amount) AS total_agreed_amount,
        MAX(start_date) AS latest_assignment_start
    FROM Project_Assignment
    GROUP BY freelancer_id
) AS assigns
    ON assigns.freelancer_id = f.freelancer_id
LEFT JOIN (
    SELECT
        pa.freelancer_id,
        AVG(r.rating) AS average_client_rating,
        COUNT(r.review_id) AS client_review_count
    FROM Project_Assignment AS pa
    JOIN Review AS r
        ON r.assignment_id = pa.assignment_id
       AND r.reviewer_type = 'Client'
    GROUP BY pa.freelancer_id
) AS ratings
    ON ratings.freelancer_id = f.freelancer_id;


CREATE OR REPLACE VIEW vw_project_payment_summary AS
SELECT
    p.project_id,
    p.client_id,
    p.title,
    p.posted_date,
    p.budget,
    p.status AS project_status,
    pa.assignment_id,
    pa.freelancer_id,
    pa.agreed_amount,
    pa.assignment_status,
    COALESCE(pay.total_paid, 0.00) AS total_paid,
    CASE
        WHEN pa.assignment_id IS NULL THEN NULL
        ELSE GREATEST(pa.agreed_amount - COALESCE(pay.total_paid, 0.00), 0.00)
    END AS outstanding_amount,
    CASE
        WHEN pa.assignment_id IS NULL THEN 'No Assignment'
        WHEN COALESCE(pay.total_paid, 0.00) <= 0 THEN 'Unpaid'
        WHEN COALESCE(pay.total_paid, 0.00) < pa.agreed_amount THEN 'Partially Paid'
        ELSE 'Paid'
    END AS payment_progress_status
FROM Project AS p
LEFT JOIN Project_Assignment AS pa
    ON pa.project_id = p.project_id
LEFT JOIN (
    SELECT
        assignment_id,
        SUM(CASE WHEN payment_status = 'Completed' THEN amount_paid ELSE 0 END)
            AS total_paid
    FROM Payment
    GROUP BY assignment_id
) AS pay
    ON pay.assignment_id = pa.assignment_id;
