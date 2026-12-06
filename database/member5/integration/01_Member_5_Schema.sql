-- PUSL2019 Coursework C1 - Member 5: Payment and Review Management
-- Submitted by Member 5 (Chamath); newline syntax cleanup by Member 6 for repository integration.
-- 01 - TABLES, TRIGGERS AND USER-DEFINED FUNCTIONS
-- Database: ai_freelance_platform   |   Target: XAMPP MariaDB / phpMyAdmin
--
-- Run AFTER Member 4's real Project_Assignment table exists.
-- This file is SAFE TO RE-RUN: it never deletes rows. The tables are created only if they
-- are missing (CREATE TABLE IF NOT EXISTS). The functions and triggers are dropped and
-- created again, which does not remove any data.
-- If your Payment/Review tables have an OLD structure (for example no foreign key), run
-- 00_RESET_Member_5_Tables_DELETES_DATA.sql first. That reset deletes all their rows.
--
-- Both foreign keys (Payment -> Project_Assignment and Review -> Project_Assignment) are
-- defined ONCE, inside the CREATE TABLE statements below. They are not added anywhere else.
--
-- RULES (A1 and A3 agreed by the group on 6 Dec 2026; the others are written in the report):
--   A1. Platform fee is 10% (fn_calculate_platform_fee).
--   A2. Only Completed payments count toward the paid total.
--   A3. Overpayment rule: a Completed payment that would push the Completed total above
--       agreed_amount is REJECTED (the project guide says reject or flag).
--   A4. Review rule: a review is allowed only when assignment_status = 'Completed'.
--   A5. Freelancer rating = average of CLIENT reviews over all of that freelancer's assignments.
--   A6. Member 4's provided schema uses status values Active, Completed and Cancelled, and the column
--       payment_progress_status ENUM('Unpaid','Partially Paid','Paid'), which only these triggers change.

-- If the group database has a different name, change this USE line.
USE ai_freelance_platform;

DROP FUNCTION IF EXISTS fn_freelancer_overall_rating;   -- old name from an earlier draft
DROP FUNCTION IF EXISTS fn_freelancer_average_rating;
DROP FUNCTION IF EXISTS fn_calculate_platform_fee;

-- ============================================================
-- 1. Payment table
-- ============================================================
CREATE TABLE IF NOT EXISTS Payment (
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
    ),
    CONSTRAINT fk_payment_assignment
        FOREIGN KEY (assignment_id) REFERENCES Project_Assignment(assignment_id)
) ENGINE=InnoDB;

-- ============================================================
-- 2. Review table
-- ============================================================
CREATE TABLE IF NOT EXISTS Review (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    assignment_id INT NOT NULL,
    reviewer_type VARCHAR(20) NOT NULL,
    rating INT NOT NULL,
    comment_text TEXT,
    review_date DATE NOT NULL DEFAULT (CURRENT_DATE),
    CONSTRAINT chk_review_rating CHECK (rating BETWEEN 1 AND 5),
    CONSTRAINT chk_reviewer_type CHECK (reviewer_type IN ('Client', 'Freelancer')),
    CONSTRAINT uq_assignment_reviewer UNIQUE (assignment_id, reviewer_type),
    CONSTRAINT fk_review_assignment
        FOREIGN KEY (assignment_id) REFERENCES Project_Assignment(assignment_id)
) ENGINE=InnoDB;

-- ============================================================
-- 3. UDF 1: platform fee (10%, agreed by the group)
-- ============================================================
DELIMITER //
CREATE FUNCTION fn_calculate_platform_fee(
    p_amount DECIMAL(12,2)
)
RETURNS DECIMAL(12,2)
DETERMINISTIC
BEGIN
    IF p_amount < 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Amount cannot be negative';
    END IF;
    RETURN ROUND(p_amount * 0.10, 2);
END //
DELIMITER ;

-- ============================================================
-- 4. UDF 2: freelancer rating (by freelancer_id) - the required rating UDF
--    Average CLIENT rating over all assignments of the freelancer; 0.00 if none.
-- ============================================================
DELIMITER //
CREATE FUNCTION fn_freelancer_average_rating(
    p_freelancer_id INT
)
RETURNS DECIMAL(3,2)
READS SQL DATA
BEGIN
    DECLARE v_rating DECIMAL(3,2);

    SELECT AVG(r.rating)
    INTO v_rating
    FROM Review r
    JOIN Project_Assignment pa ON pa.assignment_id = r.assignment_id
    WHERE pa.freelancer_id = p_freelancer_id
      AND r.reviewer_type = 'Client';

    RETURN IFNULL(v_rating, 0.00);
END //
DELIMITER ;


DROP TRIGGER IF EXISTS trg_update_payment_status;
DROP TRIGGER IF EXISTS trg_update_payment_status_after_update;
DROP TRIGGER IF EXISTS trg_update_payment_status_after_delete;
DROP TRIGGER IF EXISTS trg_prevent_overpayment_insert;
DROP TRIGGER IF EXISTS trg_prevent_overpayment_update;
DROP TRIGGER IF EXISTS trg_review_only_completed;

-- ============================================================
-- 5. Triggers: recalculate payment_progress_status (insert, update and delete)
-- ============================================================
DELIMITER //
CREATE TRIGGER trg_update_payment_status
AFTER INSERT ON Payment
FOR EACH ROW
BEGIN
    UPDATE Project_Assignment
    SET payment_progress_status =
        CASE
            WHEN (SELECT COALESCE(SUM(amount_paid), 0) FROM Payment
                  WHERE assignment_id = NEW.assignment_id
                    AND payment_status = 'Completed') = 0 THEN 'Unpaid'
            WHEN (SELECT COALESCE(SUM(amount_paid), 0) FROM Payment
                  WHERE assignment_id = NEW.assignment_id
                    AND payment_status = 'Completed') >= agreed_amount THEN 'Paid'
            ELSE 'Partially Paid'
        END
    WHERE assignment_id = NEW.assignment_id;
END //

CREATE TRIGGER trg_update_payment_status_after_update
AFTER UPDATE ON Payment
FOR EACH ROW
BEGIN
    -- Recalculate the old assignment if the payment was moved.
    IF OLD.assignment_id <> NEW.assignment_id THEN
        UPDATE Project_Assignment
        SET payment_progress_status =
            CASE
                WHEN (SELECT COALESCE(SUM(amount_paid), 0) FROM Payment
                      WHERE assignment_id = OLD.assignment_id
                        AND payment_status = 'Completed') = 0 THEN 'Unpaid'
                WHEN (SELECT COALESCE(SUM(amount_paid), 0) FROM Payment
                      WHERE assignment_id = OLD.assignment_id
                        AND payment_status = 'Completed') >= agreed_amount THEN 'Paid'
                ELSE 'Partially Paid'
            END
        WHERE assignment_id = OLD.assignment_id;
    END IF;

    -- Recalculate the new assignment.
    UPDATE Project_Assignment
    SET payment_progress_status =
        CASE
            WHEN (SELECT COALESCE(SUM(amount_paid), 0) FROM Payment
                  WHERE assignment_id = NEW.assignment_id
                    AND payment_status = 'Completed') = 0 THEN 'Unpaid'
            WHEN (SELECT COALESCE(SUM(amount_paid), 0) FROM Payment
                  WHERE assignment_id = NEW.assignment_id
                    AND payment_status = 'Completed') >= agreed_amount THEN 'Paid'
            ELSE 'Partially Paid'
        END
    WHERE assignment_id = NEW.assignment_id;
END //

CREATE TRIGGER trg_update_payment_status_after_delete
AFTER DELETE ON Payment
FOR EACH ROW
BEGIN
    UPDATE Project_Assignment
    SET payment_progress_status =
        CASE
            WHEN (SELECT COALESCE(SUM(amount_paid), 0) FROM Payment
                  WHERE assignment_id = OLD.assignment_id
                    AND payment_status = 'Completed') = 0 THEN 'Unpaid'
            WHEN (SELECT COALESCE(SUM(amount_paid), 0) FROM Payment
                  WHERE assignment_id = OLD.assignment_id
                    AND payment_status = 'Completed') >= agreed_amount THEN 'Paid'
            ELSE 'Partially Paid'
        END
    WHERE assignment_id = OLD.assignment_id;
END //
DELIMITER ;

-- ============================================================
-- 6. Triggers: reject overpayments (rule A3, agreed by the group)
-- ============================================================
DELIMITER //
CREATE TRIGGER trg_prevent_overpayment_insert
BEFORE INSERT ON Payment
FOR EACH ROW
BEGIN
    DECLARE v_agreed DECIMAL(12,2);
    DECLARE v_completed DECIMAL(12,2);

    IF NEW.payment_status = 'Completed' THEN
        SELECT agreed_amount INTO v_agreed
        FROM Project_Assignment WHERE assignment_id = NEW.assignment_id;

        SELECT COALESCE(SUM(amount_paid), 0) INTO v_completed
        FROM Payment
        WHERE assignment_id = NEW.assignment_id AND payment_status = 'Completed';

        IF v_completed + NEW.amount_paid > v_agreed THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Overpayment rejected: completed payments would exceed the agreed amount';
        END IF;
    END IF;
END //

CREATE TRIGGER trg_prevent_overpayment_update
BEFORE UPDATE ON Payment
FOR EACH ROW
BEGIN
    DECLARE v_agreed DECIMAL(12,2);
    DECLARE v_other_completed DECIMAL(12,2);

    IF NEW.payment_status = 'Completed' THEN
        SELECT agreed_amount INTO v_agreed
        FROM Project_Assignment WHERE assignment_id = NEW.assignment_id;

        SELECT COALESCE(SUM(amount_paid), 0) INTO v_other_completed
        FROM Payment
        WHERE assignment_id = NEW.assignment_id
          AND payment_status = 'Completed'
          AND payment_id <> OLD.payment_id;

        IF v_other_completed + NEW.amount_paid > v_agreed THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Overpayment rejected: completed payments would exceed the agreed amount';
        END IF;
    END IF;
END //
DELIMITER ;

-- ============================================================
-- 7. Trigger: reviews only for Completed assignments (rule A4)
-- ============================================================
DELIMITER //
CREATE TRIGGER trg_review_only_completed
BEFORE INSERT ON Review
FOR EACH ROW
BEGIN
    DECLARE v_status VARCHAR(20);

    SELECT assignment_status INTO v_status
    FROM Project_Assignment WHERE assignment_id = NEW.assignment_id;

    IF v_status IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Review rejected: assignment not found';
    ELSEIF v_status <> 'Completed' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Review rejected: the assignment must be Completed before it can be reviewed';
    END IF;
END //
DELIMITER ;

-- ============================================================
-- 8. Final check: both foreign keys must exist (expected: 2 rows, message OK)
-- ============================================================
SELECT TABLE_NAME, CONSTRAINT_NAME, REFERENCED_TABLE_NAME,
       IF((SELECT COUNT(*) FROM information_schema.KEY_COLUMN_USAGE
           WHERE TABLE_SCHEMA = DATABASE()
             AND CONSTRAINT_NAME IN ('fk_payment_assignment','fk_review_assignment')) = 2,
          'OK', 'A foreign key is missing: run 00_RESET first (it deletes data), then this file') AS check_result
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = DATABASE()
  AND CONSTRAINT_NAME IN ('fk_payment_assignment','fk_review_assignment');
-- END OF FILE 01
