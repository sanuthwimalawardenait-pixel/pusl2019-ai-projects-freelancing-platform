-- PUSL2019 Coursework C1 - Member 5: Payment and Review Management
-- Database: ai_freelance_platform
-- Earlier evidence script (4 Dec 2026), written for Member 5's own test database
-- before the shared database existed. The current scripts are in integration/.
-- Do not run it on ai_freelance_platform: its tables and functions already exist there,
-- so re-running the CREATE/INSERT statements gives duplicate-object and duplicate-data errors.
--
-- DEMO DATA: These sample assignments, payments and reviews are not real.
-- Platform fee is 10%, as agreed by the group (same as integration/01_Member_5_Schema.sql).
-- RATING UDF: Calculates the average CLIENT review rating across all
-- assignments belonging to the supplied freelancer_id.
-- INTEGRATION NOTE: Project_Assignment must contain freelancer_id and
-- Review.assignment_id must reference Project_Assignment.assignment_id.

USE ai_freelance_platform;

-- ============================================================
-- 1. Parent table used by the local Member 5 module
-- ============================================================
-- Already created in the working database. Included for documentation.
CREATE TABLE Project_Assignment (
    assignment_id INT PRIMARY KEY AUTO_INCREMENT,
    project_id INT NOT NULL UNIQUE,
    freelancer_id INT NOT NULL,
    agreed_amount DECIMAL(12,2) NOT NULL,
    payment_progress_status ENUM(
        'Unpaid', 'Partially Paid', 'Paid'
    ) NOT NULL DEFAULT 'Unpaid'
) ENGINE=InnoDB;

-- Demo parent records (already inserted in the working database).
INSERT INTO Project_Assignment
(assignment_id, project_id, freelancer_id, agreed_amount)
VALUES
(1, 101, 201, 8000.00),
(2, 102, 202, 10000.00),
(3, 103, 203, 10000.00),
(4, 104, 204, 6000.00),
(5, 105, 205, 12000.00),
(6, 106, 206, 5000.00);

-- ============================================================
-- 2. Payment table and assignment foreign key
-- ============================================================
CREATE TABLE Payment (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    assignment_id INT NOT NULL,
    amount_paid DECIMAL(12,2) NOT NULL,
    payment_date DATE NOT NULL DEFAULT (CURRENT_DATE),
    payment_status VARCHAR(20) NOT NULL DEFAULT 'Pending',
    payment_method VARCHAR(30),
    reference_no VARCHAR(60),
    CONSTRAINT chk_payment_amount CHECK (amount_paid > 0),
    CONSTRAINT chk_payment_status CHECK (
        payment_status IN ('Pending', 'Completed', 'Failed', 'Refunded')
    )
) ENGINE=InnoDB;

ALTER TABLE Payment
ADD CONSTRAINT fk_payment_assignment
FOREIGN KEY (assignment_id)
REFERENCES Project_Assignment(assignment_id);

-- Demo payment records (already inserted in the working database).
INSERT INTO Payment
(assignment_id, amount_paid, payment_date, payment_status, payment_method, reference_no)
VALUES
(1, 5000.00, '2026-11-20', 'Completed', 'Bank Transfer', 'PAY001'),
(1, 3000.00, '2026-11-22', 'Completed', 'Card', 'PAY002'),
(2, 7500.00, '2026-11-23', 'Pending', 'Bank Transfer', 'PAY003'),
(2, 2500.00, '2026-11-24', 'Completed', 'Card', 'PAY004'),
(3, 10000.00, '2026-11-25', 'Completed', 'Bank Transfer', 'PAY005'),
(3, 4000.00, '2026-11-26', 'Failed', 'Card', 'PAY006'),
(4, 6000.00, '2026-11-27', 'Completed', 'Bank Transfer', 'PAY007'),
(4, 2000.00, '2026-11-28', 'Refunded', 'Card', 'PAY008'),
(5, 8500.00, '2026-11-29', 'Pending', 'Bank Transfer', 'PAY009'),
(5, 3500.00, '2026-11-30', 'Completed', 'Card', 'PAY010');

-- ============================================================
-- 3. Review table
-- ============================================================
CREATE TABLE Review (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    assignment_id INT NOT NULL,
    reviewer_type VARCHAR(20) NOT NULL,
    rating INT NOT NULL,
    comment_text TEXT,
    review_date DATE NOT NULL DEFAULT (CURRENT_DATE),
    CONSTRAINT chk_review_rating CHECK (rating BETWEEN 1 AND 5),
    CONSTRAINT chk_reviewer_type CHECK (
        reviewer_type IN ('Client', 'Freelancer')
    ),
    CONSTRAINT uq_assignment_reviewer
        UNIQUE (assignment_id, reviewer_type)
) ENGINE=InnoDB;

-- Demo review records (already inserted in the working database).
INSERT INTO Review
(assignment_id, reviewer_type, rating, comment_text, review_date)
VALUES
(1, 'Client', 5, 'Excellent work and communication.', '2026-11-25'),
(1, 'Freelancer', 4, 'Client provided clear instructions.', '2026-11-25'),
(2, 'Client', 4, 'Good quality work.', '2026-11-26'),
(2, 'Freelancer', 5, 'Client was very cooperative.', '2026-11-26'),
(3, 'Client', 5, 'Outstanding performance.', '2026-11-27'),
(3, 'Freelancer', 4, 'Payment process was smooth.', '2026-11-27'),
(4, 'Client', 3, 'Work was satisfactory.', '2026-11-28'),
(4, 'Freelancer', 5, 'Great working experience.', '2026-11-28'),
(5, 'Client', 4, 'Completed the project successfully.', '2026-11-29'),
(5, 'Freelancer', 4, 'Professional client.', '2026-11-29');

-- ============================================================
-- 4. UDF 1: Platform fee (10%)
-- ============================================================
DELIMITER //
CREATE FUNCTION fn_calculate_platform_fee(
    p_amount DECIMAL(12,2)
)
RETURNS DECIMAL(12,2)
DETERMINISTIC
BEGIN
    DECLARE v_fee DECIMAL(12,2);

    IF p_amount < 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Amount cannot be negative';
    END IF;

    SET v_fee = ROUND(p_amount * 0.10, 2);
    RETURN v_fee;
END //
DELIMITER ;

-- ============================================================
-- 5. UDF 2: Average client rating across a freelancer's assignments
-- ============================================================
-- Uses freelancer_id, as required for a freelancer-wide rating.
-- It averages only reviews submitted by Clients.
DELIMITER //
CREATE FUNCTION fn_freelancer_average_rating(
    p_freelancer_id INT
)
RETURNS DECIMAL(3,2)
NOT DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_rating DECIMAL(3,2);

    SELECT AVG(r.rating)
    INTO v_rating
    FROM Review r
    INNER JOIN Project_Assignment pa
        ON r.assignment_id = pa.assignment_id
    WHERE pa.freelancer_id = p_freelancer_id
      AND r.reviewer_type = 'Client';

    RETURN IFNULL(v_rating, 0.00);
END //
DELIMITER ;

-- ============================================================
-- 6. Trigger: recalculate status after inserting a payment
-- ============================================================
DELIMITER //
CREATE TRIGGER trg_update_payment_status
AFTER INSERT ON Payment
FOR EACH ROW
BEGIN
    UPDATE Project_Assignment
    SET payment_progress_status =
        CASE
            WHEN (
                SELECT COALESCE(SUM(amount_paid), 0)
                FROM Payment
                WHERE assignment_id = NEW.assignment_id
                  AND payment_status = 'Completed'
            ) = 0 THEN 'Unpaid'
            WHEN (
                SELECT COALESCE(SUM(amount_paid), 0)
                FROM Payment
                WHERE assignment_id = NEW.assignment_id
                  AND payment_status = 'Completed'
            ) >= agreed_amount THEN 'Paid'
            ELSE 'Partially Paid'
        END
    WHERE assignment_id = NEW.assignment_id;
END //
DELIMITER ;

-- ============================================================
-- 7. Trigger: recalculate status after updating a payment
-- ============================================================
DELIMITER //
CREATE TRIGGER trg_update_payment_status_after_update
AFTER UPDATE ON Payment
FOR EACH ROW
BEGIN
    UPDATE Project_Assignment
    SET payment_progress_status =
        CASE
            WHEN (
                SELECT COALESCE(SUM(amount_paid), 0)
                FROM Payment
                WHERE assignment_id = NEW.assignment_id
                  AND payment_status = 'Completed'
            ) = 0 THEN 'Unpaid'
            WHEN (
                SELECT COALESCE(SUM(amount_paid), 0)
                FROM Payment
                WHERE assignment_id = NEW.assignment_id
                  AND payment_status = 'Completed'
            ) >= agreed_amount THEN 'Paid'
            ELSE 'Partially Paid'
        END
    WHERE assignment_id = NEW.assignment_id;
END //
DELIMITER ;

-- ============================================================
-- 8. Recalculate all current demo assignment statuses
-- ============================================================
UPDATE Project_Assignment pa
SET payment_progress_status =
    CASE
        WHEN (
            SELECT COALESCE(SUM(p.amount_paid), 0)
            FROM Payment p
            WHERE p.assignment_id = pa.assignment_id
              AND p.payment_status = 'Completed'
        ) = 0 THEN 'Unpaid'
        WHEN (
            SELECT COALESCE(SUM(p.amount_paid), 0)
            FROM Payment p
            WHERE p.assignment_id = pa.assignment_id
              AND p.payment_status = 'Completed'
        ) >= pa.agreed_amount THEN 'Paid'
        ELSE 'Partially Paid'
    END;

-- ============================================================
-- 9. Test queries - run individually in phpMyAdmin
-- ============================================================

-- Payment totals and calculated progress for each assignment:
SELECT
    pa.assignment_id,
    pa.agreed_amount,
    COALESCE(SUM(
        CASE WHEN p.payment_status = 'Completed'
             THEN p.amount_paid ELSE 0 END
    ), 0) AS total_paid,
    pa.payment_progress_status
FROM Project_Assignment pa
LEFT JOIN Payment p ON pa.assignment_id = p.assignment_id
GROUP BY
    pa.assignment_id, pa.agreed_amount, pa.payment_progress_status
ORDER BY pa.assignment_id;

-- Fee UDF: expected platform_fee = 100.00 and freelancer_receives = 900.00.
SELECT
    1000.00 AS payment_amount,
    fn_calculate_platform_fee(1000.00) AS platform_fee,
    1000.00 - fn_calculate_platform_fee(1000.00) AS freelancer_receives;

-- Rating UDF: expected averages from the current demo data:
-- freelancer 201 = 5.00; freelancer 202 = 4.00; freelancer 203 = 5.00.
SELECT freelancer_id,
       fn_freelancer_average_rating(freelancer_id) AS average_rating
FROM Project_Assignment
GROUP BY freelancer_id
ORDER BY freelancer_id;

-- No-review test: expected result = 0.00.
SELECT fn_freelancer_average_rating(999) AS no_review_rating;
-- Add foreign key to Review table
ALTER TABLE Review
ADD CONSTRAINT fk_review_assignment
FOREIGN KEY (assignment_id)
REFERENCES Project_Assignment(assignment_id);

-- Negative test for rating constraint (expected to FAIL; run separately):
-- INSERT INTO Review (assignment_id, reviewer_type, rating, comment_text)
-- VALUES (999, 'Client', 6, 'Invalid rating test');

-- Negative test for payment amount constraint (expected to FAIL; run separately):
-- INSERT INTO Payment (assignment_id, amount_paid, payment_date, payment_status)
-- VALUES (1, -500.00, CURRENT_DATE, 'Pending');

-- NOTE: Current test evidence showed assignment 1 has completed payments of
-- 9,000 against an agreed amount of 8,000 (overpayment demo condition).
-- The rating UDF above is now freelancer_id-based and aggregates Client
-- reviews across all assignments for that freelancer.
-- END OF MEMBER 5 SQL EVIDENCE SCRIPT
