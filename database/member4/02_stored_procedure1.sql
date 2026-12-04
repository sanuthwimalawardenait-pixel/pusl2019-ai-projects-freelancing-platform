USE ai_freelance_platform;

DROP PROCEDURE IF EXISTS sp_create_project;

DELIMITER $$
CREATE PROCEDURE sp_create_project (
  IN  p_client_id   INT,
  IN  p_title       VARCHAR(150),
  IN  p_description TEXT,
  IN  p_budget      DECIMAL(12,2),
  IN  p_deadline    DATE,
  OUT p_new_id      INT
)
BEGIN
  DECLARE v_client_status VARCHAR(20);

  SELECT account_status INTO v_client_status
  FROM client WHERE client_id = p_client_id;

  IF v_client_status IS NULL THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Client does not exist';
  END IF;

  IF v_client_status <> 'Active' THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Client account is not Active';
  END IF;

  IF p_title IS NULL OR TRIM(p_title) = '' THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Title cannot be empty';
  END IF;

  IF p_description IS NULL OR TRIM(p_description) = '' THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Description cannot be empty';
  END IF;

  IF p_budget IS NULL OR p_budget <= 0 THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Budget must be greater than 0';
  END IF;

  IF p_deadline IS NULL OR p_deadline < CURRENT_DATE THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Deadline cannot be in the past';
  END IF;

  INSERT INTO Project (client_id, title, description, budget, posted_date, deadline_date, status)
  VALUES (p_client_id, TRIM(p_title), TRIM(p_description), p_budget, CURRENT_DATE, p_deadline, 'Open');

  SET p_new_id = LAST_INSERT_ID();
END$$
DELIMITER ;