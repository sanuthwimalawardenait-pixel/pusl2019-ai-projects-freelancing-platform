USE ai_freelance_platform;

DROP TRIGGER IF EXISTS trg_proposal_guard;

DELIMITER $$
CREATE TRIGGER trg_proposal_guard
BEFORE INSERT ON Proposal
FOR EACH ROW
BEGIN
  DECLARE v_project_status    VARCHAR(20);
  DECLARE v_freelancer_status VARCHAR(20);

  SELECT status INTO v_project_status
  FROM Project WHERE project_id = NEW.project_id;

  IF v_project_status IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Project does not exist';
  END IF;
  IF v_project_status <> 'Open' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Project is not Open; proposals not allowed';
  END IF;

  SELECT account_status INTO v_freelancer_status
  FROM freelancer WHERE freelancer_id = NEW.freelancer_id;

  IF v_freelancer_status IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Freelancer does not exist';
  END IF;
  IF v_freelancer_status <> 'Active' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Freelancer account is not Active';
  END IF;
END$$
DELIMITER ;

DROP TRIGGER IF EXISTS trg_project_status_transition;

DELIMITER $$
CREATE TRIGGER trg_project_status_transition
BEFORE UPDATE ON Project
FOR EACH ROW
BEGIN
  IF NEW.status <> OLD.status THEN
    IF NOT (
      (OLD.status = 'Open'        AND NEW.status IN ('Assigned','Cancelled')) OR
      (OLD.status = 'Assigned'    AND NEW.status IN ('In Progress','Cancelled')) OR
      (OLD.status = 'In Progress' AND NEW.status IN ('Completed','Cancelled'))
    ) THEN
      SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Invalid project status transition';
    END IF;
  END IF;
END$$
DELIMITER ;

DROP TRIGGER IF EXISTS trg_assignment_guard;

DELIMITER $$
CREATE TRIGGER trg_assignment_guard
BEFORE INSERT ON Project_Assignment
FOR EACH ROW
BEGIN
  DECLARE v_project_status VARCHAR(20);
  DECLARE v_matching_pending_proposal INT DEFAULT 0;

  SELECT status INTO v_project_status
  FROM Project
  WHERE project_id = NEW.project_id;

  IF v_project_status IS NULL THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Project does not exist';
  END IF;

  IF v_project_status <> 'Open' THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Assignment requires an Open project';
  END IF;

  SELECT COUNT(*) INTO v_matching_pending_proposal
  FROM Proposal
  WHERE proposal_id = NEW.proposal_id
    AND project_id = NEW.project_id
    AND freelancer_id = NEW.freelancer_id
    AND status = 'Pending';

  IF v_matching_pending_proposal <> 1 THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Assignment must match a Pending proposal for this project and freelancer';
  END IF;
END$$
DELIMITER ;
