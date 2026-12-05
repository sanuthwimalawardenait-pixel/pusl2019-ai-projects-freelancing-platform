-- INTEGRATION REVIEW DRAFT prepared by Member 6 from Member 5's SQL evidence file.
-- For Member 5 to review before use. This draft intentionally does NOT recreate
-- Project_Assignment; it depends on Member 4's real table and assignment rows.
-- Run only after Member 4's 05_sample_data.sql on a clean MySQL/MariaDB database.
-- Working assumptions still need group confirmation: 10% platform fee and reviews
-- allowed only after assignment completion. No overpayment rejection is implemented
-- until the group confirms that rule.
USE ai_freelance_platform;

CREATE TABLE IF NOT EXISTS Payment (
  payment_id INT NOT NULL AUTO_INCREMENT,
  assignment_id INT NOT NULL,
  amount_paid DECIMAL(12,2) NOT NULL,
  payment_date DATE NOT NULL DEFAULT (CURRENT_DATE),
  payment_status VARCHAR(20) NOT NULL DEFAULT 'Pending',
  payment_method VARCHAR(30) NULL,
  reference_no VARCHAR(60) NULL,
  CONSTRAINT pk_payment PRIMARY KEY (payment_id),
  CONSTRAINT chk_payment_amount CHECK (amount_paid > 0),
  CONSTRAINT chk_payment_status CHECK
    (payment_status IN ('Pending','Completed','Failed','Refunded')),
  CONSTRAINT fk_payment_assignment FOREIGN KEY (assignment_id)
    REFERENCES Project_Assignment(assignment_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS Review (
  review_id INT NOT NULL AUTO_INCREMENT,
  assignment_id INT NOT NULL,
  reviewer_type VARCHAR(20) NOT NULL,
  rating INT NOT NULL,
  comment_text TEXT NULL,
  review_date DATE NOT NULL DEFAULT (CURRENT_DATE),
  CONSTRAINT pk_review PRIMARY KEY (review_id),
  CONSTRAINT uq_review_assignment_reviewer UNIQUE (assignment_id, reviewer_type),
  CONSTRAINT chk_review_rating CHECK (rating BETWEEN 1 AND 5),
  CONSTRAINT chk_review_reviewer CHECK (reviewer_type IN ('Client','Freelancer')),
  CONSTRAINT fk_review_assignment FOREIGN KEY (assignment_id)
    REFERENCES Project_Assignment(assignment_id)
) ENGINE=InnoDB;

DROP FUNCTION IF EXISTS fn_calculate_platform_fee;
DELIMITER $$
CREATE FUNCTION fn_calculate_platform_fee(p_amount DECIMAL(12,2))
RETURNS DECIMAL(12,2)
DETERMINISTIC
BEGIN
  IF p_amount < 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Amount cannot be negative';
  END IF;
  RETURN ROUND(p_amount * 0.10, 2);
END$$
DELIMITER ;

DROP FUNCTION IF EXISTS fn_freelancer_average_rating;
DELIMITER $$
CREATE FUNCTION fn_freelancer_average_rating(p_freelancer_id INT)
RETURNS DECIMAL(3,2)
NOT DETERMINISTIC
READS SQL DATA
BEGIN
  DECLARE v_rating DECIMAL(3,2);
  SELECT AVG(r.rating) INTO v_rating
  FROM Review r
  JOIN Project_Assignment pa ON pa.assignment_id = r.assignment_id
  WHERE pa.freelancer_id = p_freelancer_id
    AND r.reviewer_type = 'Client';
  RETURN IFNULL(v_rating, 0.00);
END$$
DELIMITER ;

DROP TRIGGER IF EXISTS trg_update_payment_status;
DELIMITER $$
CREATE TRIGGER trg_update_payment_status
AFTER INSERT ON Payment
FOR EACH ROW
BEGIN
  UPDATE Project_Assignment pa
  SET payment_progress_status =
    CASE
      WHEN COALESCE((
        SELECT SUM(p.amount_paid) FROM Payment p
        WHERE p.assignment_id = NEW.assignment_id
          AND p.payment_status = 'Completed'
      ), 0) = 0 THEN 'Unpaid'
      WHEN COALESCE((
        SELECT SUM(p.amount_paid) FROM Payment p
        WHERE p.assignment_id = NEW.assignment_id
          AND p.payment_status = 'Completed'
      ), 0) >= pa.agreed_amount THEN 'Paid'
      ELSE 'Partially Paid'
    END
  WHERE pa.assignment_id = NEW.assignment_id;
END$$
DELIMITER ;

DROP TRIGGER IF EXISTS trg_update_payment_status_after_update;
DELIMITER $$
CREATE TRIGGER trg_update_payment_status_after_update
AFTER UPDATE ON Payment
FOR EACH ROW
BEGIN
  UPDATE Project_Assignment pa
  SET payment_progress_status =
    CASE
      WHEN COALESCE((
        SELECT SUM(p.amount_paid) FROM Payment p
        WHERE p.assignment_id = NEW.assignment_id
          AND p.payment_status = 'Completed'
      ), 0) = 0 THEN 'Unpaid'
      WHEN COALESCE((
        SELECT SUM(p.amount_paid) FROM Payment p
        WHERE p.assignment_id = NEW.assignment_id
          AND p.payment_status = 'Completed'
      ), 0) >= pa.agreed_amount THEN 'Paid'
      ELSE 'Partially Paid'
    END
  WHERE pa.assignment_id = NEW.assignment_id;
END$$
DELIMITER ;

-- Review eligibility trigger included as a draft assumption; confirm this rule.
DROP TRIGGER IF EXISTS trg_review_completed_assignment_only;
DELIMITER $$
CREATE TRIGGER trg_review_completed_assignment_only
BEFORE INSERT ON Review
FOR EACH ROW
BEGIN
  DECLARE v_assignment_status VARCHAR(20) DEFAULT NULL;
  SELECT assignment_status INTO v_assignment_status
  FROM Project_Assignment
  WHERE assignment_id = NEW.assignment_id;

  IF v_assignment_status IS NULL OR v_assignment_status <> 'Completed' THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'A review is allowed only after assignment completion';
  END IF;
END$$
DELIMITER ;

-- Demonstration payments map to Member 4's project IDs rather than fabricated
-- assignment IDs. Amounts here do not exceed the agreed amounts.
INSERT INTO Payment
  (assignment_id, amount_paid, payment_status, payment_method, reference_no)
SELECT pa.assignment_id, d.amount_paid, d.payment_status, d.payment_method, d.reference_no
FROM (
  SELECT 2 AS project_id, 1000.00 AS amount_paid, 'Completed' AS payment_status, 'Bank Transfer' AS payment_method, 'M5-P01' AS reference_no
  UNION ALL SELECT 2, 3100.00, 'Pending', 'Card', 'M5-P02'
  UNION ALL SELECT 3, 3700.00, 'Completed', 'Bank Transfer', 'M5-P03'
  UNION ALL SELECT 4, 800.00, 'Completed', 'Bank Transfer', 'M5-P04'
  UNION ALL SELECT 4, 900.00, 'Completed', 'Card', 'M5-P05'
  UNION ALL SELECT 6, 3000.00, 'Completed', 'Bank Transfer', 'M5-P06'
  UNION ALL SELECT 6, 2400.00, 'Pending', 'Card', 'M5-P07'
  UNION ALL SELECT 8, 4600.00, 'Completed', 'Bank Transfer', 'M5-P08'
  UNION ALL SELECT 9, 500.00, 'Failed', 'Card', 'M5-P09'
  UNION ALL SELECT 12, 5000.00, 'Completed', 'Bank Transfer', 'M5-P10'
  UNION ALL SELECT 13, 1000.00, 'Completed', 'Card', 'M5-P11'
  UNION ALL SELECT 14, 1000.00, 'Refunded', 'Bank Transfer', 'M5-P12'
  UNION ALL SELECT 15, 3800.00, 'Completed', 'Bank Transfer', 'M5-P13'
) AS d
JOIN Project_Assignment pa ON pa.project_id = d.project_id;

-- Only assignments for projects 4 and 14 are marked Completed by Member 4's
-- current sample data, so review examples use those real assignment rows.
INSERT INTO Review (assignment_id, reviewer_type, rating, comment_text)
SELECT pa.assignment_id, d.reviewer_type, d.rating, d.comment_text
FROM (
  SELECT 4 AS project_id, 'Client' AS reviewer_type, 5 AS rating, 'Excellent work and communication.' AS comment_text
  UNION ALL SELECT 4, 'Freelancer', 4, 'The client provided clear requirements.'
  UNION ALL SELECT 14, 'Client', 4, 'Good delivery and communication.'
  UNION ALL SELECT 14, 'Freelancer', 5, 'The project brief was clear.'
) AS d
JOIN Project_Assignment pa ON pa.project_id = d.project_id;

SELECT pa.assignment_id, pa.project_id, pa.agreed_amount, pa.payment_progress_status,
       COALESCE(SUM(CASE WHEN p.payment_status='Completed' THEN p.amount_paid ELSE 0 END),0) AS completed_total
FROM Project_Assignment pa
LEFT JOIN Payment p ON p.assignment_id = pa.assignment_id
GROUP BY pa.assignment_id, pa.project_id, pa.agreed_amount, pa.payment_progress_status
ORDER BY pa.project_id;
